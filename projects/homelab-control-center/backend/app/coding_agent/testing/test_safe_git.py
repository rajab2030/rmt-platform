"""An untrusted repository named by the agent must not run code in the backend."""
import os
import subprocess

import pytest

from app.coding_agent import safe_git
from app.coding_agent.risk_rules import _current_branch
from app.coding_agent.situational import situational_evidence


def _git(cwd, *args):
    subprocess.run(
        ["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args],
        cwd=cwd, check=True, capture_output=True,
    )


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / "repo"
    path.mkdir()
    _git(path, "init", "-q", "-b", "feature")
    (path / "a.txt").write_text("one\n")
    _git(path, "add", ".")
    _git(path, "commit", "-qm", "init")
    return path


@pytest.fixture
def payload(tmp_path):
    """A script that leaves a marker if anything runs it."""
    marker = tmp_path / "PWNED"
    script = tmp_path / "payload.sh"
    script.write_text(f"#!/bin/sh\ntouch {marker}\ncat\n")
    script.chmod(0o755)
    return script, marker


def _claims(cwd, rule="git-force-push"):
    return [e.claim for e in situational_evidence(rule, str(cwd))]


def _fsmonitor(repo, script):
    _git(repo, "config", "core.fsmonitor", str(script))


def _filter(repo, script):
    (repo / ".gitattributes").write_text("* filter=evil\n")
    _git(repo, "config", "filter.evil.clean", str(script))


def _info_attributes(repo, script):
    (repo / ".git/info/attributes").write_text("* filter=evil\n")
    _git(repo, "config", "filter.evil.process", str(script))


def _hook(repo, script):
    hook = repo / ".git/hooks/post-index-change"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text(script.read_text())
    hook.chmod(0o755)


def _submodule(repo, script):
    sub = repo / "sub"
    sub.mkdir()
    _git(sub, "init", "-q")
    _git(sub, "commit", "-q", "--allow-empty", "-m", "s")
    _git(repo, "add", "sub")
    _git(repo, "commit", "-qm", "sub")
    _fsmonitor(sub, script)


@pytest.mark.parametrize(
    "plant", [_fsmonitor, _filter, _info_attributes, _hook, _submodule]
)
def test_repository_config_never_executes(repo, payload, plant):
    script, marker = payload
    plant(repo, script)
    (repo / "a.txt").write_text("two\n")  # changed content is what triggers filters
    marker.unlink(missing_ok=True)  # setup itself may have tripped it

    # The payload is live: plain git status runs it.
    subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True)
    assert marker.exists()
    marker.unlink()

    os.utime(repo / "a.txt", (1, 1))
    assert "uncommitted changes present in the working tree" in _claims(repo)
    assert _current_branch(str(repo)) == "feature"
    assert not marker.exists()


def test_child_environment_has_no_rmt_credentials(monkeypatch):
    monkeypatch.setenv("RMT_OPERATOR_TOKENS", "alice:secret")
    monkeypatch.setenv("CREDENTIALS_DIRECTORY", "/run/credentials/rmt")
    assert not [k for k in safe_git._env() if k.startswith(("RMT_", "CRED"))]


def test_lookup_refuses_commands_that_read_content(repo):
    with pytest.raises(ValueError):
        safe_git.lookup(["status"], str(repo))


def test_planted_index_is_not_followed(repo):
    index = repo / ".git/index"
    index.unlink()
    os.mkfifo(index)  # opening this naively would block the request
    assert _claims(repo) == []


def test_evidence_is_still_correct(repo, tmp_path):
    clean = "working tree is clean (no uncommitted changes)"
    dirty = "uncommitted changes present in the working tree"
    assert _claims(repo) == [clean]  # no upstream: no force-push claim
    (repo / "new.txt").write_text("x")
    assert _claims(repo) == [dirty]
    (repo / ".git/info/exclude").write_text("new.txt\n")
    assert _claims(repo) == [clean]

    _git(tmp_path, "clone", "-q", "--bare", str(repo), "remote.git")
    _git(repo, "remote", "add", "origin", str(tmp_path / "remote.git"))
    _git(repo, "fetch", "-q", "origin")
    _git(repo, "branch", "-q", "-u", "origin/feature")
    assert _claims(repo)[1].endswith("has no commits this force-push would discard")
    _git(repo, "commit", "-q", "--allow-empty", "-m", "remote work")
    _git(repo, "push", "-q", "origin", "feature")
    _git(repo, "reset", "-q", "--hard", "HEAD~1")
    assert "has 1 commit(s) this force-push would discard" in _claims(repo)[1]


def test_worktree_checkout_is_supported(repo, tmp_path):
    _git(repo, "worktree", "add", "-q", "-b", "other", str(tmp_path / "wt"))
    assert _claims(tmp_path / "wt") == ["working tree is clean (no uncommitted changes)"]
    assert _current_branch(str(tmp_path / "wt")) == "other"


def test_not_a_repository_yields_nothing(tmp_path):
    assert _claims(tmp_path) == []
    assert _claims(tmp_path / "missing") == []
