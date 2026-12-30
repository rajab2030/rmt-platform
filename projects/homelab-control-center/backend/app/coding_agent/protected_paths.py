"""Decide whether a shell command may write to a protected location.

``PATH_RULES`` govern the file-edit tools. Without this check the same files
could be changed from Bash (``sed -i``, ``>``, ``cp``, ``python -c`` ...)
without review. ``protected_write`` closes that gap: a command that names a
protected location is held unless every part that touches it is understood to
only read. A command that cannot be parsed is held too: undeterminable means
review.

Like the other rules this recognizes ordinary commands; it is not a shell
sandbox. It cannot see a path that is not spelled out: built at run time,
matched by a glob, reached through a symlink, or hidden inside a script or
patch file that the command only names.
"""
import posixpath
import re
from typing import Callable

from app.coding_agent.inert_text import (
    _ASSIGNMENT,
    _KEYWORDS,
    _LIST_KEYWORDS,
    _PYTHON,
    _RISKY_VARIABLE,
    _Segment,
    _Unparseable,
    _scan,
    _sed_is_safe,
    _unquote,
)

_END = r"(?=$|[\s'\"`;&|()<>,:*?\[\]{}])"
# Rule name -> how its locations appear inside command text.
_MENTIONS: dict[str, re.Pattern] = {
    "guard-config-edit": re.compile(
        r"\.claude(/+(\./+)*(settings|hooks|[*?\[{])|/*" + _END + ")"
    ),
    "frozen-core-edit": re.compile(r"(?<![\w.-])app/+(\./+)*core(?![\w.-])"),
    "env-file-edit": re.compile(
        r"(?<![\w.$)\]-])\.env(\.(?!example(?![\w-]))[\w-]+)?(?![\w.-])"
    ),
    "ci-config-edit": re.compile(
        r"\.github/+workflows|\.githooks|\.git/+hooks|(?i:core\.hookspath)"
    ),
}

_READERS = frozenset({
    "cat", "head", "tail", "wc", "ls", "grep", "egrep", "fgrep", "rg", "jq",
    "cut", "tr", "diff", "cmp", "stat", "du", "df", "nl", "paste", "comm",
    "basename", "dirname", "realpath", "readlink", "test", "[", "[[", "echo",
    "printf", "true", "false", "pwd", "cd", "pushd", "popd", "read", "sleep",
    "md5sum", "sha256sum", "source", ".", "column", "export", "local",
    "declare", "readonly", "set", "exit", "break", "continue", "esac",
    # Writes only to its arguments, which are checked as write targets.
    "tee",
})
_GIT_READERS = frozenset({
    "status", "diff", "log", "show", "blame", "grep", "ls-files", "ls-tree",
    "rev-parse", "rev-list", "cat-file", "check-ignore", "shortlog",
    # Record the working tree; they do not change files in it.
    "add", "commit", "push", "fetch",
})
_GH_ACTIONS = frozenset({
    "create", "comment", "edit", "review", "view", "list", "checks", "diff",
    "status",
})
_FIND_ACTIONS = ("-delete", "-exec", "-ok", "-fprint", "-fls")
_SHELLS = frozenset({
    "sh", "bash", "dash", "zsh", "ksh", "fish", "perl", "ruby", "node", "eval",
    "source", ".", "patch", "ed", "ex", "make",
})
_DECLARES = frozenset({"export", "local", "declare", "readonly", "read", "mapfile",
                       "readarray"})
_SED_RANGE = re.compile(r"/[^/]*/(,(/[^/]*/|\d+|\$))?p|\d+,/[^/]*/p")


def _plain(word: str) -> str:
    return re.sub(r"['\"\\]", "", word)


def _command_words(seg: _Segment) -> tuple[list[str], bool]:
    """The segment's words without leading keywords and assignments, and
    whether an assignment could make a program run something else."""
    words = [w.text for w in seg.words]
    risky = False
    while words:
        m = _ASSIGNMENT.match(words[0])
        if m:
            risky = risky or bool(_RISKY_VARIABLE.match(m.group(1)))
        elif words[0] not in _KEYWORDS:
            break
        words = words[1:]
    return words, risky


def _unwrap(words: list[str]) -> list[str]:
    """Strip ``timeout``/``xargs``/``env`` in front of the real command. A
    wrapper option that is not understood leaves the wrapper in place, and an
    unknown command is never a reader."""
    while words:
        name, rest = _plain(words[0]), words[1:]
        if name == "timeout" and rest and re.fullmatch(r"[\d.]+[smhd]?", rest[0]):
            words = rest[1:]
        elif name == "env" and rest and not rest[0].startswith("-"):
            while rest and _ASSIGNMENT.match(rest[0]):
                if _RISKY_VARIABLE.match(_ASSIGNMENT.match(rest[0]).group(1)):
                    return words
                rest = rest[1:]
            words = rest
        elif name == "xargs":
            while rest and rest[0].startswith("-"):
                if re.fullmatch(r"-[0rt]+|-[nPL]\d+|-I\S+", rest[0]):
                    rest = rest[1:]
                elif rest[0] in ("-n", "-P", "-L", "-I", "-d"):
                    rest = rest[2:]
                else:
                    return words
            words = rest or ["echo"]
        else:
            break
    return words


def _name(word: str) -> str:
    word = _plain(word)
    for prefix in ("/usr/bin/", "/bin/"):
        word = word.removeprefix(prefix)
    return word


def _sed_reads(args: list[str]) -> bool:
    script_seen = False
    simple: list[str] = []
    for arg in args:
        if arg.startswith("-") and arg != "-":
            if not re.fullmatch(r"-[nErsuz]*e?|--(quiet|silent|regexp-extended)", arg):
                return False  # -i and anything unknown
        elif not script_seen:
            script_seen = True
            if _SED_RANGE.fullmatch(_unquote(arg)):
                arg = "1p"
        simple.append(arg)
    # More than one -e: every script must be simple, which _sed_is_safe checks.
    return _sed_is_safe(simple)


def _git_reads(args: list[str]) -> bool:
    while len(args) >= 2 and args[0] == "-C":
        args = args[2:]
    if args and args[0] == "--no-pager":
        args = args[1:]
    if not args or args[0] not in _GIT_READERS:
        return False
    return not any(a.startswith(("--output", "--ext-diff", "--open-files", "-O"))
                   for a in args)


def _runs_checks(name: str, args: list[str]) -> bool:
    """pytest / ruff check / py_compile, directly or through ``python -m``."""
    base = name.rsplit("/", 1)[-1]
    if _PYTHON.match(base):
        if len(args) < 2 or args[0] != "-m":
            return False
        base, args = args[1], args[2:]
    if base == "pytest":
        return not any(a.startswith(("--basetemp", "--junit", "--log-file"))
                       for a in args)
    if base == "ruff":
        return (args[:1] == ["check"]
                and not any(a.startswith(("--fix", "--output-file", "-o",
                                          "--add-noqa")) for a in args))
    return base == "py_compile"


def _only_reads(words: list[str], protected: Callable[[str], bool]) -> bool:
    if not words:
        return True
    name, args = _name(words[0]), [_plain(w) for w in words[1:]]
    if name in _LIST_KEYWORDS:
        return True
    if name in ("grep", "rg"):
        return not any(a.startswith(("--pre", "--hostname-bin")) for a in args)
    if name in _READERS:
        return True
    if name == "sed":
        return _sed_reads(words[1:])
    if name == "sort":
        return not any(re.match(r"-[a-zA-Z]*o|--(o|c)", a) for a in args)
    if name == "uniq":
        return len([a for a in args if not a.startswith("-")]) <= 1
    if name == "find":
        return not any(a.startswith(_FIND_ACTIONS) for a in args)
    if name in ("awk", "gawk", "mawk"):
        return not (any(a.startswith("-") and not re.match(r"-[Fv]", a) for a in args)
                    or any(re.search(r"[>|@]|system|getline", a) for a in args))
    if name == "cp":
        # Copying *out of* a protected location is a read.
        flags = [a for a in args if a.startswith("-")]
        paths = [a for a in args if not a.startswith("-")]
        return (all(re.fullmatch(r"-[aprRvfnuT]+", f) for f in flags)
                and len(paths) >= 2 and "$" not in paths[-1]
                and not protected(paths[-1]))
    if name == "git":
        return _git_reads(args)
    if name == "gh":
        return len(args) >= 2 and args[1] in _GH_ACTIONS
    return _runs_checks(name, args)


def protected_write(
    command: str,
    cwd: str | None,
    match_path: Callable[[str], str | None],
    only: str | None = None,
) -> str | None:
    """Name of the path rule that ``command`` may violate, or None.

    ``match_path`` maps an absolute path to a path-rule name; it is used for
    words resolved against ``cwd`` and against each directory the command
    changes to. The first rule found is returned; ``only`` looks for one rule
    and ignores the others, so a command that touches several protected
    locations can be asked about each.
    """
    dirs: list[str] = [posixpath.normpath(cwd)] if cwd else []

    def in_text(text: str) -> str | None:
        text = _plain(text)
        return next((n for n, p in _MENTIONS.items()
                     if only in (None, n) and p.search(text)), None)

    def in_dir(path: str) -> str | None:
        # The trailing slash lets a rule for a directory match the directory.
        if posixpath.basename(path) == ".claude":
            name = "guard-config-edit"
        else:
            name = match_path(path) or match_path(path + "/")
        return name if only in (None, name) else None

    def in_word(word: str) -> str | None:
        found = in_text(word)
        if found:
            return found
        path = _plain(word).rsplit("=", 1)[-1]
        if not path or path.startswith(("-", "~")) or "\n" in path:
            return None
        for base in dirs or ["/"]:
            found = in_dir(posixpath.normpath(posixpath.join(base, path)))
            if found:
                return found
        return None

    try:
        segments, _ = _scan(command)
    except _Unparseable:
        found = in_text(command)
        return found or (in_dir(dirs[0]) if dirs else None)

    # First pass: directories entered, variables that hold a protected path,
    # and protected paths in text that another command may execute.
    any_mention = variable = emitted = None
    for seg in segments:
        words, _ = _command_words(seg)
        name = _name(words[0]) if words else ""
        if name in ("cd", "pushd") and len(words) > 1:
            target = _plain(words[-1])
            if target.startswith("/") or dirs:
                dirs.append(posixpath.normpath(
                    posixpath.join(dirs[-1] if dirs else "/", target)))
        said = next(filter(None, (in_word(w.text) for w in seg.words)), None)
        body = next(filter(None, (in_text(command[a:b]) for a, b in seg.heredocs)), None)
        any_mention = any_mention or said or body
        if not words or name in _LIST_KEYWORDS or name in _DECLARES:
            variable = variable or said
        if body or (name in ("echo", "printf") and (seg.piped or seg.writes)):
            emitted = emitted or body or said
    if any(w.text in ("read", "mapfile", "readarray")
           for seg in segments for w in seg.words):
        variable = variable or any_mention
    inside = next(filter(None, map(in_dir, dirs)), None)

    for seg in segments:
        words, risky = _command_words(seg)
        fed_by_xargs = bool(words) and _name(words[0]) in ("xargs", "parallel")
        words = _unwrap(words)
        name = _name(words[0]) if words else ""
        targets = [w.text for w in seg.writes]
        if name == "tee":
            targets += [w for w in words[1:] if not w.startswith("-")]
        for target in targets:
            found = in_word(target)
            if found:
                return found
            if variable and "$" in target:
                return variable

        reads = _only_reads(words, lambda p: in_word(p) is not None) and not risky
        if name in _SHELLS or _PYTHON.match(name.rsplit("/", 1)[-1]) or "/" in name:
            if emitted and (name in ("source", ".") or not reads):
                return emitted
        if reads:
            continue
        texts = [w.text for w in seg.words]
        # An env file handed to a program as its configuration is only read.
        texts = [t for i, t in enumerate(texts)
                 if not t.startswith("--env-file=")
                 and not (i and texts[i - 1] == "--env-file")]
        found = (
            next(filter(None, map(in_word, texts)), None)
            or next(filter(None, (in_text(command[a:b]) for a, b in seg.heredocs)), None)
            or (any_mention if fed_by_xargs else None)
            or (variable if any("$" in t for t in texts) else None)
            or inside
        )
        if found:
            return found
    return None
