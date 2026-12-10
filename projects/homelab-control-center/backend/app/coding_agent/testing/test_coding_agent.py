"""RMT-CAP-10 -- coding-agent command governance.

Covers: risk-rule matching, evidence assembly + verdict logic (review.py),
and the HTTP surface (isolated store, auth required, auto-allow vs. hold,
decide updates status/decided_by from the authenticated operator).
"""
import pytest
from fastapi.testclient import TestClient

from app.coding_agent import api as coding_agent_api
from app.coding_agent import config as coding_agent_config
from app.coding_agent import risk_rules
from app.coding_agent.models import EvidenceItem
from app.coding_agent.review import assess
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


# --- risk_rules.py -----------------------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "git push origin main --force",
        "git push origin main -f",
        "git push --force-with-lease origin main",
        "git -C /repo push --force",
        "git -c advice.pushUpdateRejected=false push origin main -f",
    ],
)
def test_git_force_push_matches(command):
    match = risk_rules.classify(command)
    assert match is not None
    assert match.rule.name == "git-force-push"


def test_git_push_of_feature_branch_does_not_match():
    assert risk_rules.classify("git push origin feature/x") is None


def test_git_hard_reset_matches():
    match = risk_rules.classify("git reset --hard HEAD~1")
    assert match is not None
    assert match.rule.name == "git-hard-reset"


def test_git_soft_reset_does_not_match():
    assert risk_rules.classify("git reset --soft HEAD~1") is None


def test_recursive_delete_matches():
    match = risk_rules.classify("rm -rf ./build")
    assert match is not None
    assert match.rule.name == "recursive-delete"


@pytest.mark.parametrize("command", [
    "rm -rf /tmp/scratch/foo",
    "rm -rf /tmp/../home/example",
    "rm -rf /tmp-not-scratch",
    "rm -r -f /home/example",
    "rm --recursive --force /home/example",
    "rm -Rf /home/example",
])
def test_recursive_delete_always_requires_review(command):
    assert risk_rules.classify(command).rule.name == "recursive-delete"


def test_plain_rm_does_not_match():
    assert risk_rules.classify("rm ./file.txt") is None


def test_sudo_matches():
    match = risk_rules.classify("sudo systemctl status nginx")
    assert match is not None
    assert match.rule.name == "sudo"


def test_service_restart_matches():
    match = risk_rules.classify("systemctl restart uptime-kuma")
    assert match is not None
    assert match.rule.name == "service-restart"


def test_unrelated_command_does_not_match():
    assert risk_rules.classify("ls -la") is None


# --- review.py ---------------------------------------------------------------


def _no_signal_evidence():
    # A medium-risk rule item leans "neutral"; no history, no situational
    # signal -- nothing leans approve or reject.
    return [EvidenceItem(source="policy_rule", claim="matched", leans="neutral")]


def test_verdict_no_signal_defaults_to_reject():
    from app.coding_agent.review import _verdict

    assert _verdict(_no_signal_evidence()) == "reject"


def test_verdict_reject_leaning_evidence_rejects():
    from app.coding_agent.review import _verdict

    evidence = [
        EvidenceItem(source="policy_rule", claim="matched", leans="neutral"),
        EvidenceItem(source="situational", claim="dirty tree", leans="reject"),
    ]
    assert _verdict(evidence) == "reject"


def test_verdict_approve_leaning_with_no_reject_signal_approves():
    from app.coding_agent.review import _verdict

    evidence = [
        EvidenceItem(source="policy_rule", claim="matched", leans="neutral"),
        EvidenceItem(source="history", claim="3 approved / 0 rejected", leans="approve"),
    ]
    assert _verdict(evidence) == "approve"


def test_verdict_mixed_reject_wins():
    from app.coding_agent.review import _verdict

    evidence = [
        EvidenceItem(source="policy_rule", claim="matched", leans="reject"),
        EvidenceItem(source="history", claim="3 approved / 0 rejected", leans="approve"),
    ]
    assert _verdict(evidence) == "reject"


def test_assess_high_risk_rule_with_no_repo_signal_defaults_reject(tmp_path):
    match = risk_rules.classify("git reset --hard HEAD~1")
    evidence, verdict = assess(match.rule, str(tmp_path))
    assert verdict == "reject"
    assert any(e.source == "policy_rule" and e.leans == "reject" for e in evidence)


def test_assess_history_evidence_included(tmp_path):
    from app.coding_agent.models import CommandHold

    match = risk_rules.classify("sudo reboot")
    # Seed two approved decisions for this rule.
    for _ in range(2):
        hold = CommandHold(
            command="sudo reboot",
            cwd=str(tmp_path),
            risk_rule=match.rule.name,
            risk_level=match.rule.risk_level,
            verdict="approve",
            status="approved",
        )
        command_hold_store.create(hold)

    evidence, verdict = assess(match.rule, str(tmp_path))
    history_items = [e for e in evidence if e.source == "history"]
    assert len(history_items) == 1
    assert history_items[0].leans == "approve"
    assert verdict == "approve"


# --- api.py --------------------------------------------------------------


def test_routes_disabled_by_default(client):
    resp = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": "/tmp"},
    )
    assert resp.status_code == 503


def test_propose_auto_allows_non_matching_command(client, enabled):
    resp = client.post(
        "/coding-agent/propose",
        json={"command": "ls -la", "cwd": "/tmp"},
    )
    assert resp.status_code == 200
    assert resp.json() == {"decision": "auto_allow"}
    assert command_hold_store.all() == []


def test_propose_matching_command_creates_hold(client, enabled, tmp_path):
    resp = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": str(tmp_path)},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["decision"] == "hold"
    assert body["review"]["risk_rule"] == "git-hard-reset"
    assert len(body["review"]["evidence"]) >= 1

    holds = command_hold_store.all()
    assert len(holds) == 1
    assert holds[0].status == "pending"


@pytest.mark.parametrize("command", [
    "rm -rf /tmp/../home/example", "rm -r -f /home/example",
    "git -C /repo push --force",
])
def test_reported_bypasses_are_held_by_api(client, enabled, tmp_path, command):
    response = client.post(
        "/coding-agent/propose", json={"command": command, "cwd": str(tmp_path)},
    )
    assert response.status_code == 200
    assert response.json()["decision"] == "hold"
    assert command_hold_store.all()[0].status == "pending"


def test_decide_approve_updates_status_and_decided_by(client, enabled, tmp_path):
    propose_resp = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": str(tmp_path)},
    )
    hold_id = propose_resp.json()["hold_id"]

    decide_resp = client.post(
        "/coding-agent/decide", json={"hold_id": hold_id, "approved": True}
    )
    assert decide_resp.status_code == 200
    decided = decide_resp.json()
    assert decided["status"] == "approved"
    assert decided["decided_by"] == "local-dev"  # auth disabled in the suite


def test_decide_rejects_unknown_hold(client, enabled):
    resp = client.post(
        "/coding-agent/decide", json={"hold_id": "does-not-exist", "approved": True}
    )
    assert resp.status_code == 404


def test_propose_matching_command_notifies(client, enabled, tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(
        coding_agent_api, "notify_held", lambda **kwargs: calls.append(kwargs)
    )

    resp = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": str(tmp_path)},
    )
    hold_id = resp.json()["hold_id"]

    assert len(calls) == 1
    assert calls[0]["kind"] == "coding_agent_command"
    assert calls[0]["component"] == "git-hard-reset"
    assert calls[0]["approval_id"] == hold_id


def test_propose_auto_allow_does_not_notify(client, enabled, monkeypatch):
    calls = []
    monkeypatch.setattr(
        coding_agent_api, "notify_held", lambda **kwargs: calls.append(kwargs)
    )

    client.post("/coding-agent/propose", json={"command": "ls -la", "cwd": "/tmp"})

    assert calls == []


def test_decide_twice_conflicts(client, enabled, tmp_path):
    propose_resp = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": str(tmp_path)},
    )
    hold_id = propose_resp.json()["hold_id"]
    client.post("/coding-agent/decide", json={"hold_id": hold_id, "approved": True})

    resp = client.post(
        "/coding-agent/decide", json={"hold_id": hold_id, "approved": False}
    )
    assert resp.status_code == 409


def test_list_holds_filters_by_status(client, enabled, tmp_path):
    propose_resp = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": str(tmp_path)},
    )
    hold_id = propose_resp.json()["hold_id"]
    client.post("/coding-agent/decide", json={"hold_id": hold_id, "approved": True})

    pending = client.get("/coding-agent/holds", params={"status": "pending"}).json()
    approved = client.get("/coding-agent/holds", params={"status": "approved"}).json()
    assert pending["holds"] == []
    assert len(approved["holds"]) == 1


def test_decide_requires_auth(client, enabled, monkeypatch):
    monkeypatch.setenv("RMT_AUTH_ENABLED", "true")
    monkeypatch.setenv("RMT_OPERATOR_TOKENS", "alice:secret")

    resp = client.post(
        "/coding-agent/decide", json={"hold_id": "whatever", "approved": True}
    )
    assert resp.status_code == 401


# --- agent tokens + fail-closed (agent governance phase 1b) ---------------------


@pytest.fixture
def agent_auth(monkeypatch):
    monkeypatch.setenv("RMT_AUTH_ENABLED", "true")
    monkeypatch.setenv("RMT_OPERATOR_TOKENS", "alice:op-secret,claude-code:legacy-op")
    monkeypatch.setenv("RMT_CODING_AGENT_TOKENS", "claude-code:agent-secret")
    monkeypatch.delenv("CREDENTIALS_DIRECTORY", raising=False)


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_agent_token_can_propose_and_poll(client, enabled, agent_auth, tmp_path):
    resp = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": str(tmp_path)},
        headers=_auth("agent-secret"),
    )
    assert resp.status_code == 200
    hold_id = resp.json()["hold_id"]
    poll = client.get(f"/coding-agent/holds/{hold_id}", headers=_auth("agent-secret"))
    assert poll.status_code == 200 and poll.json()["status"] == "pending"


def test_agent_token_cannot_decide_or_list(client, enabled, agent_auth, tmp_path):
    hold_id = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": str(tmp_path)},
        headers=_auth("agent-secret"),
    ).json()["hold_id"]
    decide = client.post(
        "/coding-agent/decide", json={"hold_id": hold_id, "approved": True},
        headers=_auth("agent-secret"),
    )
    assert decide.status_code == 401
    assert client.get("/coding-agent/holds", headers=_auth("agent-secret")).status_code == 401
    assert command_hold_store.get(hold_id).status == "pending"


def test_operator_token_named_like_agent_cannot_decide(client, enabled, agent_auth, tmp_path):
    hold_id = client.post(
        "/coding-agent/propose",
        json={"command": "git reset --hard", "cwd": str(tmp_path)},
        headers=_auth("agent-secret"),
    ).json()["hold_id"]
    resp = client.post(
        "/coding-agent/decide", json={"hold_id": hold_id, "approved": True},
        headers=_auth("legacy-op"),
    )
    assert resp.status_code == 403
    ok = client.post(
        "/coding-agent/decide", json={"hold_id": hold_id, "approved": False},
        headers=_auth("op-secret"),
    )
    assert ok.status_code == 200 and ok.json()["decided_by"] == "alice"


def test_agent_token_is_not_an_operator_token_elsewhere(client, agent_auth):
    assert client.get("/ops/holds", headers=_auth("agent-secret")).status_code == 401


def test_unauthenticated_propose_and_poll_refused(client, enabled, agent_auth):
    assert client.post(
        "/coding-agent/propose", json={"command": "ls", "cwd": "/tmp"}
    ).status_code == 401
    assert client.get("/coding-agent/holds/x").status_code == 401
    assert client.get("/coding-agent/holds/x", headers=_auth("wrong")).status_code == 401


@pytest.mark.parametrize(
    "command",
    ["sudo id", "ls && sudo id", "cd /tmp\nsudo id", "echo $(sudo id)", "(sudo id)"],
)
def test_sudo_in_command_position_matches(command):
    match = risk_rules.classify(command)
    assert match is not None and match.rule.name == "sudo"


def test_sudo_as_plain_word_does_not_match():
    assert risk_rules.classify("echo pseudo sudoers") is None


def test_propose_marks_sudo_fail_closed_even_when_another_rule_wins(client, enabled, tmp_path):
    resp = client.post(
        "/coding-agent/propose", json={"command": "sudo rm -rf /x", "cwd": str(tmp_path)}
    ).json()
    assert resp["review"]["risk_rule"] == "recursive-delete"
    assert resp["fail_closed"] is True
    other = client.post(
        "/coding-agent/propose", json={"command": "git reset --hard", "cwd": str(tmp_path)}
    ).json()
    assert other["fail_closed"] is False
