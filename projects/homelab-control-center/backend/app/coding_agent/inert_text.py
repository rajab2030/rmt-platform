"""Mask command text the shell never executes, before risk matching.

The CAP-10 command rules are regexes over the raw command, so they also match
words that are only data: a ``cat >> notes.md <<'EOF'`` body that mentions
``sudo``, a ``git commit -m "... rm -rf ..."`` message, a ``grep 'sudo'``
pattern. Each such false positive holds the agent for review, and a
fail-closed rule then blocks it outright.

``mask_inert_text`` returns the command with those spans replaced by ``_`` so
the rules only see executable text. It is deliberately conservative: it masks
only when it understands the whole command, and returns the command unchanged
(so it is matched exactly as before) when

* the quoting or heredocs cannot be parsed with confidence (unterminated
  quotes, ``$'...'``, a double-quoted string or expanding heredoc that holds a
  command substitution, a heredoc with no terminator);
* any command in it is outside a small allowlist of commands that never
  execute text (``bash``, ``ssh``, ``xargs``, ``./script``, ``awk``, a ``sed``
  script that is not a plain print or substitution, ``python -c`` ...), since
  masked text could reach such a command through a pipe or a written file;
* any word names a location that is executed later (shell startup files,
  ``*.sh``, git hooks, systemd units, cron, sudoers, ``.claude/``);
* an assignment sets a variable that makes a program execute something
  (``LD_PRELOAD``, ``BASH_ENV``, ``GIT_*``, ``*PAGER``, ``*EDITOR`` ...).

What is masked, when none of the above applies:

* comments;
* heredoc bodies fed to ``cat``/``tee``, to ``git commit|tag|notes``, to
  ``gh pr|issue|release create|comment|edit|review``, or to ``python -`` when
  the body uses no process-spawning or dynamic-code API;
* quoted strings in ``echo``, ``printf``, ``grep`` family, ``jq``, a safe ``sed``,
  ``git commit|tag|notes|log|grep|show``, the ``gh`` subcommands above, and
  assignment-only segments.

Like the rules themselves, this recognizes common commands; it is not a shell
sandbox.
"""
import re
from dataclasses import dataclass, field

_MASK = "_"


class _Unparseable(Exception):
    pass


@dataclass
class _Word:
    text: str
    start: int


@dataclass
class _Segment:
    words: list[_Word] = field(default_factory=list)
    quotes: list[tuple[int, int]] = field(default_factory=list)
    heredocs: list[tuple[int, int]] = field(default_factory=list)
    # Not used for masking; read by ``protected_paths``.
    writes: list[_Word] = field(default_factory=list)  # output-redirect targets
    piped: bool = False  # output goes to the next segment


_KEYWORDS = frozenset({
    "if", "then", "else", "elif", "fi", "do", "done", "while", "until",
    "!", "{", "}", "time",
})
# Segments led by these hold word lists, not commands.
_LIST_KEYWORDS = frozenset({"for", "select"})

# Commands that never interpret their input or arguments as code.
_SAFE_COMMANDS = frozenset({
    "cd", "pwd", "echo", "printf", "cat", "tee", "head", "tail", "wc", "ls",
    "grep", "egrep", "fgrep", "rg", "ugrep", "jq", "sort", "uniq", "cut",
    "tr", "diff", "cmp", "mkdir", "touch", "cp", "mv", "rm", "rmdir", "stat",
    "date", "true", "false", "test", "[", "[[", "]]", "read", "basename",
    "dirname", "realpath", "readlink", "file", "du", "df", "sleep", "column",
    "nl", "paste", "comm", "id", "whoami", "hostname", "uname", "git", "gh",
    "sed", "journalctl",
})
_QUOTE_DATA_COMMANDS = frozenset({
    "echo", "printf", "grep", "egrep", "fgrep", "rg", "ugrep", "jq",
    "sed",  # only reached once _sed_is_safe accepted the script
})
_GIT_TEXT_SUBCOMMANDS = frozenset({"commit", "tag", "notes"})
_GIT_QUOTE_SUBCOMMANDS = _GIT_TEXT_SUBCOMMANDS | {"log", "grep", "show"}
_GH_OBJECTS = frozenset({"pr", "issue", "release"})
_GH_TEXT_ACTIONS = frozenset({"create", "comment", "edit", "review"})

_ASSIGNMENT = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=")
_RISKY_VARIABLE = re.compile(
    r"^(LD_\w*|BASH_ENV|ENV|SHELL|PROMPT_COMMAND|PYTHONSTARTUP|PYTHONHOME|"
    r"GIT_\w*|\w*PAGER|\w*EDITOR|PERL5OPT|NODE_OPTIONS)$"
)
_PYTHON = re.compile(r"^python(3(\.\d+)?)?$")
# Locations whose contents are executed later.
_EXECUTED_LOCATION = re.compile(
    r"\.(sh|bash|zsh|ksh|fish|profile|service|timer|desktop)\b"
    r"|(^|/)\.[\w.-]*rc\b|(^|/)\.(bash_profile|bash_login|zprofile|zshenv|zlogin)\b"
    r"|\.git/hooks|\.githooks|cron|sudoers|systemd|authorized_keys|\.claude/(settings|hooks)"
)
# Python bodies that could run commands or code we did not see.
_PYTHON_EXEC = re.compile(
    r"\b(subprocess|pty|__import__|importlib|runpy|ctypes|multiprocessing|"
    r"socket)\b"
    r"|\bos\s*\.\s*(system|popen|exec\w*|spawn\w*|posix_spawn\w*|fork\w*)"
    r"|(?<!\bre\.)(?<!\w)(exec|eval|compile|getattr)\s*\("
)
# A string literal in a python body that is a path to such a location (prose
# that merely mentions "systemd" or ".service" is not).
_PYTHON_LOCATION_LITERAL = re.compile(
    r"""['"][^\s'"]*(\.(sh|bash|zsh|ksh|fish|profile|service|timer|desktop)"""
    r"""|/\.[\w.-]*rc|/\.(bash_profile|bash_login|zprofile|zshenv|zlogin))['"]"""
    r"""|['"][^\s'"]*(\.git/hooks|\.githooks|/cron|sudoers|authorized_keys"""
    r"""|\.claude/(settings|hooks)|/systemd/)[^\s'"]*['"]"""
)
_REDIRECT = re.compile(r"<<<|<<-|<<|>>|>&|<&|>\||<>|<|>")
_DELIM_STOP = set(" \t\n;&|<>()")


def _scan(cmd: str) -> tuple[list[_Segment], list[tuple[int, int]]]:
    segments = [_Segment()]
    comments: list[tuple[int, int]] = []
    pending: list[tuple[str, bool, bool, _Segment]] = []
    n = len(cmd)
    i = 0
    word_start: int | None = None
    redirecting = False

    def end_word(j: int) -> None:
        nonlocal word_start, redirecting
        if word_start is not None:
            word = _Word(cmd[word_start:j], word_start)
            segments[-1].words.append(word)
            if redirecting:
                segments[-1].writes.append(word)
            word_start = None
            redirecting = False

    def new_segment() -> None:
        nonlocal redirecting
        segments.append(_Segment())
        redirecting = False

    def read_delimiter(j: int, strip_tabs: bool) -> int:
        while j < n and cmd[j] in " \t":
            j += 1
        delim: list[str] = []
        quoted = False
        while j < n and cmd[j] not in _DELIM_STOP:
            ch = cmd[j]
            if ch in "'\"":
                k = cmd.find(ch, j + 1)
                if k < 0:
                    raise _Unparseable
                delim.append(cmd[j + 1:k])
                quoted = True
                j = k + 1
            elif ch == "\\":
                delim.append(cmd[j + 1:j + 2])
                quoted = True
                j += 2
            elif ch == "$":
                raise _Unparseable
            else:
                delim.append(ch)
                j += 1
        text = "".join(delim)
        if not text:
            raise _Unparseable
        pending.append((text, strip_tabs, quoted, segments[-1]))
        return j

    def consume_heredocs(j: int) -> int:
        for delim, strip_tabs, quoted, seg in pending:
            body_start = j
            while True:
                if j >= n:
                    raise _Unparseable  # no terminator
                k = cmd.find("\n", j)
                k = n if k < 0 else k
                line = cmd[j:k]
                if (line.lstrip("\t") if strip_tabs else line) == delim:
                    body = cmd[body_start:j]
                    if not quoted and ("$(" in body or "`" in body):
                        raise _Unparseable  # runs a command substitution
                    seg.heredocs.append((body_start, j))
                    j = k + 1
                    break
                j = k + 1
        pending.clear()
        return j

    while i < n:
        c = cmd[i]
        if c in " \t":
            end_word(i)
            i += 1
        elif c == "\n":
            end_word(i)
            new_segment()
            i += 1
            if pending:
                i = consume_heredocs(i)
        elif c == "\\":
            if cmd[i + 1:i + 2] == "\n":
                end_word(i)
            elif word_start is None:
                word_start = i
            i += 2
        elif c == "'":
            if word_start is None:
                word_start = i
            k = cmd.find("'", i + 1)
            if k < 0:
                raise _Unparseable
            segments[-1].quotes.append((i + 1, k))
            i = k + 1
        elif c == '"':
            if word_start is None:
                word_start = i
            k = i + 1
            while k < n and cmd[k] != '"':
                if cmd[k] == "\\":
                    k += 2
                    continue
                if cmd[k] == "`" or cmd.startswith("$(", k):
                    raise _Unparseable
                k += 1
            if k >= n:
                raise _Unparseable
            segments[-1].quotes.append((i + 1, k))
            i = k + 1
        elif c == "$" and cmd[i + 1:i + 2] == "'":
            raise _Unparseable
        elif c == "$" and cmd[i + 1:i + 2] == "{":
            k = cmd.find("}", i + 2)
            if k < 0 or any(q in cmd[i:k] for q in "'\"`") or "$(" in cmd[i:k]:
                raise _Unparseable
            if word_start is None:
                word_start = i
            i = k + 1
        elif c == "&" and cmd[i + 1:i + 2] == ">":
            end_word(i)
            redirecting = True
            i += 3 if cmd.startswith("&>>", i) else 2
        elif c in ";&|()`" or cmd.startswith("$(", i):
            end_word(i)
            segments[-1].piped = (
                c == "|" and cmd[i + 1:i + 2] != "|" and cmd[i - 1:i] != "|"
            )
            new_segment()
            i += 2 if c == "$" else 1
        elif c in "<>":
            end_word(i)
            op = _REDIRECT.match(cmd, i).group(0)
            i += len(op)
            redirecting = op in (">", ">>", ">|", ">&", "<>")
            if op in ("<<", "<<-"):
                i = read_delimiter(i, op == "<<-")
            elif op in (">&", "<&"):
                m = re.compile(r"\s*(\d+-?|-)").match(cmd, i)
                if m:
                    i = m.end()
                    redirecting = False
        elif c == "#" and word_start is None:
            k = cmd.find("\n", i)
            k = n if k < 0 else k
            comments.append((i, k))
            i = k
        else:
            if word_start is None:
                word_start = i
            i += 1
    end_word(n)
    if pending:
        raise _Unparseable
    return segments, comments


def _unquote(word: str) -> str:
    if len(word) >= 2 and word[0] == word[-1] and word[0] in "'\"":
        return word[1:-1]
    return word


def _sed_is_safe(args: list[str]) -> bool:
    """A sed call is safe when its script is a plain print range or one
    substitution without the ``e`` (execute) or ``w`` (write) flag."""
    scripts: list[str] = []
    expect_script = False
    for arg in args:
        if expect_script:
            scripts.append(_unquote(arg))
            expect_script = False
        elif arg in ("-e", "--expression"):
            expect_script = True
        elif arg.startswith(("-f", "--file")):
            return False
        elif arg.startswith("-"):
            continue
        elif not scripts:
            scripts.append(_unquote(arg))
    if not scripts:
        return False
    for script in scripts:
        if re.fullmatch(r"\d*(,(\d+|\$))?[pd]|\$[pd]", script):
            continue
        if len(script) < 2 or script[0] != "s" or script[1].isalnum():
            return False
        d = script[1]
        parts = re.split(r"(?<!\\)" + re.escape(d), script[2:])
        if len(parts) != 3 or not re.fullmatch(r"[gpIi0-9]*", parts[2]):
            return False
    return True


def _python_reads_stdin(args: list[str]) -> bool:
    for arg in args:
        if arg == "-":
            return True
        if arg.startswith("-") and "c" not in arg and "m" not in arg:
            continue
        return False
    return False


@dataclass
class _Plan:
    quotes: bool
    heredocs: bool


def _plan(seg: _Segment) -> _Plan | None:
    """What may be masked in ``seg``; None means the whole command is
    vetoed (nothing anywhere is masked)."""
    words = [w.text for w in seg.words]
    idx = 0
    while idx < len(words):
        m = _ASSIGNMENT.match(words[idx])
        if m:
            if _RISKY_VARIABLE.match(m.group(1)):
                return None
            idx += 1
        elif words[idx] in _KEYWORDS:
            idx += 1
        else:
            break
    if idx >= len(words):
        # Assignments / keywords only: values are data.
        return _Plan(quotes=True, heredocs=False)
    command, args = words[idx], words[idx + 1:]
    if command in _LIST_KEYWORDS:
        return _Plan(quotes=False, heredocs=False)
    if _PYTHON.match(command.rsplit("/", 1)[-1]) and _python_reads_stdin(args):
        return _Plan(quotes=False, heredocs=True) if seg.heredocs else None
    if command not in _SAFE_COMMANDS:
        return None
    if command == "sed" and not _sed_is_safe(args):
        return None
    if any(a.startswith("--pre") for a in args):
        return None  # rg/ugrep --pre runs a command
    if command == "git":
        sub = args[0] if args else ""
        return _Plan(quotes=sub in _GIT_QUOTE_SUBCOMMANDS,
                     heredocs=sub in _GIT_TEXT_SUBCOMMANDS)
    if command == "gh":
        text = (len(args) >= 2 and args[0] in _GH_OBJECTS
                and args[1] in _GH_TEXT_ACTIONS)
        return _Plan(quotes=text, heredocs=text)
    return _Plan(quotes=command in _QUOTE_DATA_COMMANDS,
                 heredocs=command in ("cat", "tee"))


def mask_inert_text(command: str) -> str:
    """Return ``command`` with non-executed text replaced by ``_`` (newlines
    kept), or ``command`` unchanged when masking is not provably safe."""
    try:
        segments, comments = _scan(command)
    except _Unparseable:
        return command
    spans: list[tuple[int, int]] = list(comments)
    for seg in segments:
        if any(_EXECUTED_LOCATION.search(w.text) for w in seg.words):
            return command
        if not seg.words:
            if seg.quotes or seg.heredocs:
                return command
            continue
        plan = _plan(seg)
        if plan is None:
            return command
        command_word = next(
            (w.text for w in seg.words
             if not _ASSIGNMENT.match(w.text) and w.text not in _KEYWORDS),
            "",
        )
        if _PYTHON.match(command_word.rsplit("/", 1)[-1]):
            for start, end in seg.heredocs:
                body = command[start:end]
                if _PYTHON_EXEC.search(body) or _PYTHON_LOCATION_LITERAL.search(body):
                    return command
        if plan.quotes:
            spans.extend(seg.quotes)
        if plan.heredocs:
            spans.extend(seg.heredocs)
    if not spans:
        return command
    chars = list(command)
    for start, end in spans:
        for k in range(start, end):
            if chars[k] != "\n":
                chars[k] = _MASK
    return "".join(chars)
