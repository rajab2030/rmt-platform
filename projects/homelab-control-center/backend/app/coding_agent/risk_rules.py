"""RMT-CAP-10: deterministic risk classification for a proposed shell command
(``RULES``) or a proposed file edit (``PATH_RULES``).

A small, explicit, reviewable pattern list -- not an LLM. A command matching
none of these is never intercepted (auto-allow, zero cost). Adding a rule is
a one-line, reviewable diff, same spirit as ``REMEDIATION_POLICY``.
"""
import posixpath
import re
import shlex
import subprocess
from dataclasses import dataclass
from typing import Callable

from app.coding_agent.inert_text import mask_inert_text
from app.coding_agent.protected_paths import protected_write

DEFAULT_BRANCHES = frozenset({"master", "main"})


@dataclass(frozen=True)
class RiskRule:
    name: str
    pattern: re.Pattern
    risk_level: str  # "high" | "medium"
    description: str
    # Optional second check, run only after ``pattern`` matched. Receives the
    # matched command and the proposing cwd (None for pure classification)
    # and returns False to let the command through. A check that cannot
    # determine its answer must return True: undeterminable means review.
    refine: Callable[[str, str | None], bool] | None = None
    # When True, a hold for this rule must never fail open: if no human
    # decides before the hook's poll timeout (or the backend vanishes while
    # it polls), the hook BLOCKS instead of letting the command through.
    fail_closed: bool = False


def _current_branch(cwd: str) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "symbolic-ref", "--quiet", "--short", "HEAD"],
            cwd=cwd, capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def _push_targets_default_branch(command: str, cwd: str | None) -> bool:
    """True when a non-force ``git push`` may update master/main.

    An explicit refspec decides on its own; a push with no refspec goes to
    the current branch, read from ``cwd``. If anything can't be determined
    (unparseable quoting, ``git -C``, no cwd, not a repo), the result is True.
    """
    segment = re.search(r"\bgit\b[^\n;&|]*?\bpush\b[^\n;&|]*", command)
    if segment is None:
        return True
    try:
        tokens = shlex.split(segment.group(0))
    except ValueError:
        return True
    if "push" not in tokens:
        return True
    push_at = tokens.index("push")
    if "-C" in tokens[:push_at]:
        return True  # pushes from another repository: branch unknown here
    args = tokens[push_at + 1:]
    if any(a in ("--all", "--mirror") for a in args):
        return True
    positional = [a for a in args if not a.startswith("-")]
    refspecs = positional[1:]  # positional[0] is the remote
    if refspecs:
        for spec in refspecs:
            dst = spec.lstrip("+").rsplit(":", 1)[-1]
            dst = dst.removeprefix("refs/heads/")
            if dst in DEFAULT_BRANCHES or dst == "HEAD":
                return True
        return False
    if cwd is None:
        return True
    branch = _current_branch(cwd)
    # None covers a detached HEAD too (symbolic-ref fails): reviewed.
    return branch is None or branch in DEFAULT_BRANCHES


# ``git`` with any global options (``-C dir``, ``-c k=v``) before a subcommand.
_GIT = r"\bgit(\s+-[^\s;&|]+(\s+[^\s;&|-][^\s;&|]*)?)*\s+"

# Programs that run the command that follows them, with their options. The
# repeats are possessive (``*+``): a pattern that backtracks on long input
# would outlast the hook's request timeout, and the hook then fails open.
_RUN_PREFIX = (
    r"((env|exec|nohup|time|nice|timeout|xargs|stdbuf|setsid|if|then|else|do|while|until|!"
    r"|command(?!\s+-[vV]))"
    r"(\s+-[uICSa]\s+[^\s;&|]+|\s+-[^\s;&|]+|\s+\d[\w.]*|\s+[A-Za-z_]\w*=[^\s;&|]*)*+\s+"
    r"|[A-Za-z_]\w*=[^\s;&|]*\s+)*+"
)

RULES: list[RiskRule] = [
    RiskRule(
        "git-force-push",
        re.compile(r"\bgit\b(?>[^\n;&|]*?\bpush\b)[^\n;&|]*(--force(-with-lease)?\b|\s-[a-zA-Z]*f[a-zA-Z]*\b)"),
        "high",
        "irreversible remote history rewrite",
    ),
    RiskRule(
        "git-remote-ref-delete",
        re.compile(r"\bgit\b(?>[^\n;&|]*?\bpush\b)[^\n;&|]*(\s--delete\b|\s-d\b|\s\+?:\S+)"),
        "medium",
        "deletes a branch or tag on the remote",
    ),
    RiskRule(
        "git-push-default-branch",
        re.compile(r"\bgit\b[^\n;&|]*?\bpush\b"),
        "medium",
        "publishes commits to master/main of a public repository",
        refine=_push_targets_default_branch,
    ),
    RiskRule(
        "gh-pr-merge",
        re.compile(r"\bgh\s+pr\s+merge\b"),
        "medium",
        "merges a pull request into its base branch",
    ),
    RiskRule(
        "git-hard-reset",
        re.compile(_GIT + r"reset\b[^\n;&|]*\s--hard\b"),
        "high",
        "discards local work irreversibly",
    ),
    RiskRule(
        "git-clean-force",
        re.compile(_GIT + r"clean\b[^\n;&|]*\s(-[a-zA-Z]*f[a-zA-Z]*|--force)\b"),
        "medium",
        "irreversibly deletes untracked files",
    ),
    RiskRule(
        "recursive-delete",
        re.compile(r"\brm\b[^\n;&|]*?(\s-[a-zA-Z]*[rR][a-zA-Z]*\b|\s--recursive\b)"),
        "high",
        "unrecoverable recursive deletion",
    ),
    RiskRule(
        "find-delete",
        re.compile(r"\bfind\b[^\n;&|]*\s(-delete\b|-(exec|ok)(dir)?\s+(/\S*/)?rm\b)"),
        "high",
        "unrecoverable deletion of every file the search matches",
    ),
    RiskRule(
        "sudo",
        # Command position: start, after ; & | (covers && and ||), a newline,
        # or a subshell / command-substitution opener; optionally behind a
        # program that runs it (``env sudo``) or spelled as a path.
        re.compile(r"(^|[;&|\n(`{])[ \t]*+" + _RUN_PREFIX + r"(/[^\s;&|]*/)?sudo(?![\w.-])"),
        "medium",
        "elevated privilege",
        fail_closed=True,
    ),
    RiskRule(
        "service-restart",
        re.compile(r"\bsystemctl\b[^\n;&|]*?\s(stop|restart|reload|disable|mask|kill)\b"),
        "medium",
        "affects a running service",
    ),
    RiskRule(
        "caddy-reload",
        re.compile(r"\bcaddy\s+(reload|stop)\b"),
        "medium",
        "changes the live reverse-proxy configuration",
    ),
    RiskRule(
        "docker-compose-down-volumes",
        re.compile(r"\bdocker(\s+compose|-compose)\b[^\n;&|]*\bdown\b[^\n;&|]*(\s-v\b|\s--volumes\b)"),
        "high",
        "removes a stack together with its data volumes",
    ),
    RiskRule(
        "docker-compose-down",
        re.compile(r"\bdocker(\s+compose|-compose)\b[^\n;&|]*\bdown\b"),
        "medium",
        "stops and removes a running stack's containers",
    ),
    RiskRule(
        "docker-volume-delete",
        re.compile(
            r"\bdocker\s+(volume\s+(rm|remove|prune)\b"
            r"|system\s+prune\b[^\n;&|]*\s--volumes\b)"
        ),
        "high",
        "deletes Docker volumes together with their data",
    ),
    RiskRule(
        "volume-restore",
        re.compile(r"\brestore-volume\.sh\b"),
        "high",
        "overwrites a Docker volume's data from a backup",
    ),
]


# File-edit rules, matched against a normalized path rather than a command
# (the hook proposes Edit/Write/MultiEdit/NotebookEdit targets here). First
# match wins. ``classify`` applies the same rules to shell commands that may
# write to these locations; see ``protected_paths``.
PATH_RULES: list[RiskRule] = [
    RiskRule(
        "guard-config-edit",
        re.compile(r"(^|/)\.claude/(settings(\.local)?\.json$|hooks/)"),
        "high",
        "edits the coding agent's own governance hook configuration",
        # Otherwise the agent could switch its guard off by waiting.
        fail_closed=True,
    ),
    RiskRule(
        "frozen-core-edit",
        re.compile(r"(^|/)backend/app/core/"),
        "high",
        "edits the frozen Core (domains must not modify app/core/**)",
    ),
    RiskRule(
        "env-file-edit",
        re.compile(r"(^|/)\.env(\.(?!example$)[^/]+)?$"),
        "medium",
        "edits an environment file that may hold secrets",
    ),
    RiskRule(
        "ci-config-edit",
        re.compile(r"(^|/)(\.github/workflows/|\.githooks/)"),
        "medium",
        "edits CI or git-hook enforcement",
    ),
]

@dataclass(frozen=True)
class RiskMatch:
    rule: RiskRule


def classify(command: str, cwd: str | None = None) -> RiskMatch | None:
    """Return the first matching rule, or None if the command matches nothing.

    ``cwd`` is only consulted by rules with a ``refine`` check (a bare
    ``git push`` reads the current branch there).

    Recursive deletion is reviewed even under /tmp: textual prefixes cannot
    prove confinement in the presence of traversal, symlinks or shell syntax.
    These patterns recognize common commands; they are not a shell sandbox.

    Text the shell never executes (comments, data heredocs, commit messages,
    search patterns) is masked first; see ``inert_text``.

    A command that matches no command rule is still held, under the matching
    file-edit rule, when it may write to a protected location. That check reads
    the unmasked command, since masking can hide a quoted path.
    """
    masked = mask_inert_text(command)
    for rule in RULES:
        if not rule.pattern.search(masked):
            continue
        if rule.refine is not None and not rule.refine(masked, cwd):
            continue
        return RiskMatch(rule=rule)
    name = protected_write(command, cwd, _path_rule_name)
    if name is not None:
        return RiskMatch(rule=next(r for r in PATH_RULES if r.name == name))
    return None


def _path_rule_name(path: str) -> str | None:
    match = classify_path(path)
    return match.rule.name if match else None


def fail_closed(command: str, cwd: str | None = None) -> bool:
    """True if ANY fail-closed rule matches ``command`` -- not only the first
    match ``classify`` reports, so ``sudo rm -rf x`` (classified as
    recursive-delete) still fails closed. The same holds for a shell write to
    a location whose file-edit rule fails closed."""
    masked = mask_inert_text(command)
    for rule in RULES:
        if not rule.fail_closed or not rule.pattern.search(masked):
            continue
        if rule.refine is not None and not rule.refine(masked, cwd):
            continue
        return True
    return any(
        protected_write(command, cwd, _path_rule_name, only=rule.name)
        for rule in PATH_RULES if rule.fail_closed
    )


def classify_path(file_path: str) -> RiskMatch | None:
    """Return the first matching file-edit rule for ``file_path``, or None.

    The path is normalized (``..`` collapsed) before matching. The hook
    resolves symlinks first, so the path here is the real target.
    """
    normalized = posixpath.normpath(file_path.replace("\\", "/"))
    for rule in PATH_RULES:
        if rule.pattern.search(normalized):
            return RiskMatch(rule=rule)
    return None
