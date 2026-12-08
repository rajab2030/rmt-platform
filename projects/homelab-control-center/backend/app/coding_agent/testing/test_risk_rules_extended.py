"""Agent-governance Phase 1: the default-branch push, remote ref deletion, PR
merge and stack/proxy rules, plus the file-edit (path) rules."""
import subprocess

import pytest
from fastapi.testclient import TestClient

from app.coding_agent import config as coding_agent_config
from app.coding_agent import risk_rules
from app.coding_agent.store import CommandHoldStorage, command_hold_store
import app.main as main_module


@pytest.fixture(autouse=True)
def _isolate_store(monkeypatch):
    monkeypatch.setattr(command_hold_store, "_storage", CommandHoldStorage(file_path=None))


@pytest.fixture
def enabled(monkeypatch):
    monkeypatch.setattr(coding_agent_config, "enabled", lambda: True)


@pytest.fixture
def client():
    return TestClient(main_module.app)


def _repo_on_branch(path, branch):
    subprocess.run(["git", "init", "-q", "-b", branch, str(path)], check=True)
    return str(path)


def _rule(command, cwd=None):
    match = risk_rules.classify(command, cwd)
    return match.rule.name if match else None


# --- default-branch push -----------------------------------------------------


@pytest.mark.parametrize("command", [
    "git push origin master",
    "git push origin main",
    "git push origin HEAD:master",
    "git push origin feature:refs/heads/main",
    "git push origin +topic:master",
    "git push --all origin",
    "git -C /elsewhere push",
    "git push origin HEAD",
    "cd /repo && git push origin master",
])
def test_push_to_default_branch_is_held(command):
    assert _rule(command) == "git-push-default-branch"


@pytest.mark.parametrize("command", [
    "git push origin feature/x",
    "git push -u origin fix-123",
    "git push origin topic:topic",
])
def test_push_of_other_branch_is_allowed(command):
    assert _rule(command) is None


def test_bare_push_on_master_is_held(tmp_path):
    cwd = _repo_on_branch(tmp_path, "master")
    assert _rule("git push", cwd) == "git-push-default-branch"


def test_bare_push_on_feature_branch_is_allowed(tmp_path):
    cwd = _repo_on_branch(tmp_path, "feature-x")
    assert _rule("git push", cwd) is None
    assert _rule("git push origin", cwd) is None


def test_bare_push_with_undeterminable_branch_is_held(tmp_path):
    # Not a git repository: the branch can't be read, so the push is reviewed.
    assert _rule("git push", str(tmp_path)) == "git-push-default-branch"
    assert _rule("git push", None) == "git-push-default-branch"


def test_unparseable_quoting_is_held():
    assert _rule("git push origin 'feature") == "git-push-default-branch"


def test_force_push_still_wins_over_default_branch_rule():
    assert _rule("git push --force origin master") == "git-force-push"


# --- other command rules -----------------------------------------------------


@pytest.mark.parametrize("command,expected", [
    ("git push --delete origin v1.0", "git-remote-ref-delete"),
    ("git push origin -d old-branch", "git-remote-ref-delete"),
    ("git push origin :refs/tags/v1.0", "git-remote-ref-delete"),
    ("gh pr merge 12 --squash", "gh-pr-merge"),
    ("systemctl --user restart rmt", "service-restart"),
    ("sudo -n true; systemctl reload caddy", "sudo"),
    ("systemctl reload caddy", "service-restart"),
    ("systemctl disable uptime-kuma", "service-restart"),
    ("caddy reload --config /etc/caddy/Caddyfile", "caddy-reload"),
    ("cd docker/stacks/portainer && docker compose down", "docker-compose-down"),
    ("docker-compose -f x.yml down", "docker-compose-down"),
    ("docker compose down -v", "docker-compose-down-volumes"),
    ("docker compose down --volumes --remove-orphans", "docker-compose-down-volumes"),
    ("scripts/restore-volume.sh portainer_data backup.tgz", "volume-restore"),
])
def test_new_command_rules(command, expected):
    assert _rule(command) == expected


@pytest.mark.parametrize("command", [
    "systemctl status caddy",
    "systemctl --user list-timers",
    "docker compose up -d",
    "docker compose ps",
    "gh pr view 12",
    "caddy validate --config /etc/caddy/Caddyfile",
    "git tag v1.0",
])
def test_read_only_or_constructive_commands_are_allowed(command):
    assert _rule(command) is None


# --- file-edit rules ---------------------------------------------------------


@pytest.mark.parametrize("path,expected", [
    ("/home/u/repo/.claude/settings.json", "guard-config-edit"),
    ("/home/u/repo/.claude/settings.local.json", "guard-config-edit"),
    ("/home/u/repo/.claude/hooks/coding_agent_guard.py", "guard-config-edit"),
    ("/home/u/.claude/settings.json", "guard-config-edit"),
    ("/r/projects/homelab-control-center/backend/app/core/intelligence/x.py", "frozen-core-edit"),
    ("/r/backend/app/budget/../core/x.py", "frozen-core-edit"),
    ("/r/experiments/mcr2_banking/.env", "env-file-edit"),
    ("/r/backend/.env.production", "env-file-edit"),
    ("/r/.github/workflows/ci.yml", "ci-config-edit"),
    ("/r/.githooks/pre-push", "ci-config-edit"),
])
def test_path_rules(path, expected):
    match = risk_rules.classify_path(path)
    assert match is not None and match.rule.name == expected


@pytest.mark.parametrize("path", [
    "/r/frontend/.env.example",
    "/r/backend/app/budget/service.py",
    "/r/backend/app/coding_agent/core_helpers.py",
    "/home/u/.claude/projects/x/memory/MEMORY.md",
    "/r/docs/environment.md",
    "/r/.github/ISSUE_TEMPLATE/bug.md",
])
def test_path_rules_leave_ordinary_files_alone(path):
    assert risk_rules.classify_path(path) is None


# --- API routing -------------------------------------------------------------


def test_propose_file_edit_uses_path_rules(client, enabled, tmp_path):
    resp = client.post("/coding-agent/propose", json={
        "command": "Edit /r/backend/app/core/x.py",
        "cwd": str(tmp_path),
        "file_path": "/r/backend/app/core/x.py",
    })
    body = resp.json()
    assert body["decision"] == "hold"
    assert body["review"]["risk_rule"] == "frozen-core-edit"
    assert body["review"]["verdict"] == "reject"  # high risk leans reject
    assert command_hold_store.all()[0].command == "Edit /r/backend/app/core/x.py"


def test_propose_ordinary_file_edit_auto_allows(client, enabled, tmp_path):
    resp = client.post("/coding-agent/propose", json={
        "command": "Edit /r/docs/x.md", "cwd": str(tmp_path), "file_path": "/r/docs/x.md",
    })
    assert resp.json() == {"decision": "auto_allow"}
    assert command_hold_store.all() == []


def test_file_path_is_not_classified_as_a_command(client, enabled, tmp_path):
    # A path whose text looks like a risky command must not hit command rules.
    resp = client.post("/coding-agent/propose", json={
        "command": "Write /r/notes/rm -rf x.md", "cwd": str(tmp_path),
        "file_path": "/r/notes/rm -rf x.md",
    })
    assert resp.json() == {"decision": "auto_allow"}


def test_bare_push_on_master_is_held_by_api(client, enabled, tmp_path):
    cwd = _repo_on_branch(tmp_path, "master")
    resp = client.post("/coding-agent/propose", json={"command": "git push", "cwd": cwd})
    assert resp.json()["review"]["risk_rule"] == "git-push-default-branch"


def test_bare_push_on_detached_head_is_held(tmp_path):
    cwd = _repo_on_branch(tmp_path, "feature-x")
    git = ["git", "-C", cwd, "-c", "user.name=t", "-c", "user.email=t@t.invalid"]
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "x"], check=True)
    subprocess.run([*git, "checkout", "-q", "--detach"], check=True)
    assert _rule("git push", cwd) == "git-push-default-branch"
