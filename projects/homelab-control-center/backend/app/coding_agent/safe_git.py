"""Read facts from an untrusted git repository without running its code.

The proposing agent chooses ``cwd``, so everything in that repository --
including ``.git/config`` -- is attacker-controlled input. Git runs programs
named there (``core.fsmonitor``, ``filter.*.clean``, hooks, ssh/ext
transports), which would execute as the backend user.

Two rules keep that from happening:

* In the real repository only ref/path lookups run (:func:`lookup`). They
  touch no worktree content, and every transport is disabled so a partial
  clone cannot trigger a fetch.
* Anything that reads content runs in a throwaway git directory
  (:func:`snapshot`) with our own config: it borrows the repository's objects
  and a copy of its index, but none of its config, hooks or attributes file.

The child environment carries no RMT credentials. Every failure returns None:
"cannot be determined" is a valid answer for all callers.
"""
import os
import shutil
import stat
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

_TIMEOUT_S = 5
_MAX_COPY_BYTES = 100 * 1024 * 1024


def _env(**extra: str) -> dict[str, str]:
    env = {
        "PATH": os.environ.get("PATH", os.defpath),
        "LC_ALL": "C",
        "GIT_ALLOW_PROTOCOL": "none",  # no transport, whatever the config says
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_TERMINAL_PROMPT": "0",
    }
    if "HOME" in os.environ:  # the backend user's own safe.directory settings
        env["HOME"] = os.environ["HOME"]
    env.update(extra)
    return env


def _run(args: list[str], cwd: str, env: dict[str, str]) -> str | None:
    try:
        proc = subprocess.run(
            ["git", *args], cwd=cwd, env=env, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=_TIMEOUT_S,
        )
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None
    return proc.stdout if proc.returncode == 0 else None


def lookup(args: list[str], cwd: str) -> str | None:
    """Run a ref/path lookup (``rev-parse``, ``symbolic-ref``) in ``cwd``.

    Only for commands that never read worktree content or run hooks."""
    if args[0] not in ("rev-parse", "symbolic-ref"):
        raise ValueError(f"not a lookup command: {args[0]}")
    out = _run(["-c", "core.fsmonitor=false", *args], cwd, _env())
    return out.strip() if out is not None else None


def _copy_regular(src: Path, dst: Path) -> bool:
    """Copy a plain file only: a planted FIFO, device or symlink is refused."""
    try:
        fd = os.open(src, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return False
    with os.fdopen(fd, "rb") as fh:
        info = os.fstat(fh.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > _MAX_COPY_BYTES:
            return False
        with open(dst, "wb") as out:
            shutil.copyfileobj(fh, out)
        # Git compares index mtime with file mtimes to spot racy entries.
        os.utime(dst, ns=(info.st_atime_ns, info.st_mtime_ns))
    return True


@contextmanager
def snapshot(cwd: str):
    """Yield ``run(args) -> str | None`` bound to a throwaway git directory
    that shares ``cwd``'s objects, HEAD commit and index; None if ``cwd`` is
    not a repository that can be read this way."""
    dirs = lookup(
        ["rev-parse", "--path-format=absolute", "--absolute-git-dir",
         "--git-common-dir", "--show-toplevel"], cwd,
    )
    head = lookup(["rev-parse", "--verify", "--quiet", "HEAD"], cwd)
    parts = dirs.split("\n") if dirs else []
    if head is None or len(parts) != 3:
        yield None
        return
    git_dir, common_dir, worktree = (Path(p) for p in parts)

    with tempfile.TemporaryDirectory(prefix="rmt-git-") as tmp:
        root = Path(tmp)
        (root / "objects" / "info").mkdir(parents=True)
        (root / "refs").mkdir()
        (root / "info").mkdir()
        (root / "objects" / "info" / "alternates").write_text(
            f"{common_dir / 'objects'}\n"
        )
        (root / "HEAD").write_text(f"{head}\n")
        (root / "config").write_text(
            "[core]\n\trepositoryformatversion = 0\n\tbare = false\n"
        )
        if not _copy_regular(git_dir / "index", root / "index"):
            yield None
            return
        _copy_regular(common_dir / "info" / "exclude", root / "info" / "exclude")
        env = _env(
            GIT_DIR=tmp, GIT_WORK_TREE=str(worktree),
            GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
        )
        yield lambda args: _run(args, str(worktree), env)
