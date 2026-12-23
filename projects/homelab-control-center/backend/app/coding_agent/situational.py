"""RMT-CAP-10: evidence source 3 -- a cheap, read-only situational check.

Git-specific for v1: whether uncommitted changes are present
(``git status --porcelain``), and, for a force-push specifically, whether the
remote has commits the operation would discard
(``git rev-list --left-right --count``). Each check is present only when
determinable (a real git repo, a real upstream) -- never guessed, never a
filler claim when nothing can be checked.

``cwd`` comes from the governed agent, so every git call goes through
``safe_git``, which never runs programs the repository's own config names.
"""
import re

from app.coding_agent import safe_git
from app.coding_agent.models import EvidenceItem

_UPSTREAM_COUNTS_RE = re.compile(r"^\s*(\d+)\s+(\d+)\s*$")


def _uncommitted_changes(cwd: str) -> EvidenceItem | None:
    with safe_git.snapshot(cwd) as run:
        # Submodules carry their own config; status would run git inside them.
        out = run(["status", "--porcelain", "--ignore-submodules=all"]) if run else None
    if out is None:
        return None
    if out.strip():
        return EvidenceItem(
            source="situational",
            claim="uncommitted changes present in the working tree",
            leans="reject",
        )
    return EvidenceItem(
        source="situational",
        claim="working tree is clean (no uncommitted changes)",
        leans="neutral",
    )


def _force_push_would_discard(cwd: str) -> EvidenceItem | None:
    upstream = safe_git.lookup(
        ["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], cwd
    )
    upstream_commit = safe_git.lookup(["rev-parse", "--verify", "--quiet", "@{u}"], cwd)
    if not upstream or not upstream_commit:
        return None

    with safe_git.snapshot(cwd) as run:
        out = (
            run(["rev-list", "--left-right", "--count", f"HEAD...{upstream_commit}"])
            if run else None
        )
    if out is None:
        return None
    m = _UPSTREAM_COUNTS_RE.match(out)
    if not m:
        return None
    remote_ahead = int(m.group(2))

    if remote_ahead > 0:
        return EvidenceItem(
            source="situational",
            claim=(
                f"remote '{upstream}' has {remote_ahead} commit(s) this "
                "force-push would discard"
            ),
            leans="reject",
        )
    return EvidenceItem(
        source="situational",
        claim=f"remote '{upstream}' has no commits this force-push would discard",
        leans="neutral",
    )


def situational_evidence(risk_rule: str, cwd: str) -> list[EvidenceItem]:
    """Return every determinable situational :class:`EvidenceItem` for this
    rule in this working directory. Zero items when nothing is
    determinable (not a real git repo, no upstream, etc.)."""
    items: list[EvidenceItem] = []

    uncommitted = _uncommitted_changes(cwd)
    if uncommitted is not None:
        items.append(uncommitted)

    if risk_rule == "git-force-push":
        force_push = _force_push_would_discard(cwd)
        if force_push is not None:
            items.append(force_push)

    return items
