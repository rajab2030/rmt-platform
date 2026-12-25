"""Agent gateway security: propose-only tokens, one proposal per grant,
domain-bound grants, and separation of duties that survives a restart."""
import threading
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

import app.agent.adapter as adapter_mod
import app.core.intelligence.actions.approval_service as approval_service
import app.ops.held_holds as held_holds
import app.ops.separation as sep
from app.agent import loop_config
from app.agent.adapter import _resolve_adapter_name, propose_and_govern
from app.agent.authority import AuthorityGrantStorage, authority_store
from app.agent.contract import AgentIdentity, AgentIntent, AgentProposal
from app.agent.preview import preview_proposal
from app.core.intelligence.actions.approval_storage import (
    ApprovalHoldStorage,
    ApprovalRecordStorage,
)
from app.core.intelligence.actions.models import ActionType
from app.ops.auth import require_operator, require_proposer

AGENT = {"Authorization": "Bearer agent-secret"}
ALICE = {"Authorization": "Bearer alice-secret"}
BOB = {"Authorization": "Bearer bob-secret"}


@pytest.fixture(autouse=True)
def _isolate(monkeypatch):
    monkeypatch.setattr(authority_store, "_storage", AuthorityGrantStorage(file_path=None))
    monkeypatch.setattr(sep, "_storage", sep.HoldProvenanceStorage(file_path=None))
    monkeypatch.setattr(approval_service, "approval_hold_storage", ApprovalHoldStorage())
    monkeypatch.setattr(approval_service, "approval_record_storage", ApprovalRecordStorage())
    monkeypatch.setattr(adapter_mod, "record_learning", lambda *a, **k: None)
    monkeypatch.setattr(adapter_mod, "resolve_adapter_name", lambda: "simulation")
    monkeypatch.setattr(loop_config, "AGENT_ENABLED", True)
    monkeypatch.setenv("RMT_AUTH_ENABLED", "true")
    monkeypatch.setenv("RMT_OPERATOR_TOKENS", "alice:alice-secret,bob:bob-secret")
    monkeypatch.setenv("RMT_AGENT_TOKENS", "bot:agent-secret")
    monkeypatch.setenv("RMT_AUTH_SEPARATION", "true")
    monkeypatch.setenv("RMT_RATELIMIT_ENABLED", "false")


@pytest.fixture
def client():
    import app.main as main_app

    with TestClient(main_app.app) as c:
        yield c


def _proposal(grant_id, context="homelab"):
    return AgentProposal(
        identity=AgentIdentity(agent_id="bot", operational_context=context),
        intent=AgentIntent(
            goal="g", target="t", mechanism=ActionType.CREATE, confidence=95
        ),
        grant_id=grant_id,
    )


def _body(grant_id, agent_id="helper", **extra):
    return {"agent_id": agent_id, "goal": "g", "target": "t", "mechanism": "create",
            "confidence": 95, "grant_id": grant_id, **extra}


def _grant(client, headers=ALICE):
    r = client.post("/agent/authority/grant", headers=headers,
                    json={"operation": "create", "target": "t"})
    assert r.status_code == 200
    return r.json()["grant_id"]


# --- propose-only agent credential -------------------------------------------


@pytest.mark.parametrize("method,path,kwargs", [
    ("POST", "/agent/authority/grant", {"json": {"operation": "create", "target": "t"}}),
    ("GET", "/agent/status", {}),
    ("GET", "/agent/authority", {}),
    ("POST", "/approve", {"params": {"approval_id": "x"}}),
    ("POST", "/homelab/approve", {"params": {"approval_id": "x"}}),
    ("POST", "/execute", {"params": {"operation": "start", "target": "t"}}),
    ("GET", "/ops/holds", {}),
])
def test_agent_token_is_refused_outside_the_propose_routes(client, method, path, kwargs):
    assert client.request(method, path, headers=AGENT, **kwargs).status_code == 401


@pytest.mark.parametrize("path", ["/agent/act", "/agent/act/preview", "/agent/act/llm"])
def test_propose_routes_still_require_a_credential(client, path):
    assert client.post(path, json=_body(None)).status_code == 401
    assert client.post(
        path, json=_body(None), headers={"X-API-Key": "wrong"}
    ).status_code == 401


def test_agent_token_name_overrides_the_claimed_agent_id(client):
    r = client.post("/agent/act", headers=AGENT, json=_body(_grant(client)))
    assert r.json()["decision"] == "hold"
    assert r.json()["agent_id"] == "bot"


@pytest.mark.parametrize("tokens", ["alice:other-secret", "bot:alice-secret"])
def test_startup_refuses_an_agent_that_is_also_an_operator(monkeypatch, tokens):
    import app.main as main_app

    monkeypatch.setenv("RMT_AGENT_TOKENS", tokens)
    with pytest.raises(RuntimeError, match="RMT_AGENT_TOKENS"):
        with TestClient(main_app.app):
            pass


def test_misconfigured_auth_fails_closed_on_propose_routes(monkeypatch):
    monkeypatch.setenv("RMT_AUTH_ENABLED", "maybe")
    with pytest.raises(HTTPException) as exc:
        require_proposer(SimpleNamespace(state=SimpleNamespace()), "Bearer agent-secret", None)
    assert exc.value.status_code == 503


def test_agent_tokens_can_come_from_a_systemd_credential(monkeypatch, tmp_path):
    (tmp_path / "RMT_AGENT_TOKENS").write_text("filebot:file-secret\n")
    (tmp_path / "RMT_OPERATOR_TOKENS").write_text("alice:alice-secret\n")
    monkeypatch.setenv("CREDENTIALS_DIRECTORY", str(tmp_path))
    req = SimpleNamespace(state=SimpleNamespace())
    who = require_proposer(req, "Bearer file-secret", None)
    assert (who.name, who.is_agent) == ("filebot", True)
    with pytest.raises(HTTPException):
        require_operator(req, "Bearer file-secret", None)


# --- separation of duties ------------------------------------------------------


def test_proposer_cannot_approve_by_claiming_another_agent_id(client):
    held = client.post("/agent/act", headers=BOB, json=_body(_grant(client))).json()
    for path in ("/approve", "/homelab/approve"):
        r = client.post(path, params={"approval_id": held["approval_id"]}, headers=BOB)
        assert r.status_code == 403
        assert "approver_is_proposer" in r.text


def test_a_second_operator_can_approve_an_agent_token_proposal(client):
    held = client.post("/agent/act", headers=AGENT, json=_body(_grant(client))).json()
    params = {"approval_id": held["approval_id"]}
    assert client.post("/approve", params=params, headers=ALICE).status_code == 403
    r = client.post("/approve", params=params, headers=BOB)
    assert r.status_code == 200 and r.json()["status"] == "executed"


def test_separation_survives_a_restart(tmp_path, monkeypatch):
    db = tmp_path / "evidence.db"
    monkeypatch.setattr(sep, "_storage", sep.HoldProvenanceStorage(file_path=db))
    sep.record_hold_provenance(
        "a1", grant_id="g", granted_by="alice", agent_id="x", proposed_by="bob"
    )
    monkeypatch.setattr(sep, "_storage", sep.HoldProvenanceStorage(file_path=db))
    assert sep.check_separation("a1", "alice") == (False, "approver_is_grantor")
    assert sep.check_separation("a1", "bob") == (False, "approver_is_proposer")
    assert sep.check_separation("a1", "carol") == (True, "ok")


def test_agent_hold_without_provenance_is_denied():
    grant = authority_store.grant("create", "t", "alice")
    out = propose_and_govern(_proposal(grant.grant_id), proposed_by="bot")
    sep.reset()
    assert sep.check_separation(out.approval_id, "carol") == (False, "provenance_missing")


# --- one grant, one proposal -------------------------------------------------


def test_concurrent_proposals_cannot_share_a_grant(monkeypatch):
    """Every thread passes the advisory check before any may continue, which is
    the interleaving that used to admit them all."""
    n = 8
    barrier = threading.Barrier(n)
    real = adapter_mod.resolve_proposal

    def resolve_then_wait(proposal):
        resolution = real(proposal)
        assert resolution.auth_ok
        barrier.wait(timeout=10)
        return resolution

    monkeypatch.setattr(adapter_mod, "resolve_proposal", resolve_then_wait)
    grant = authority_store.grant("create", "t", "alice")
    decisions = []
    threads = [
        threading.Thread(target=lambda: decisions.append(
            propose_and_govern(_proposal(grant.grant_id)).decision))
        for _ in range(n)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)
    assert sorted(decisions) == ["hold"] + ["no_authority"] * (n - 1)
    assert len(approval_service.approval_hold_storage.get_all()) == 1


@pytest.mark.parametrize("status,consumed", [
    ("policy_denied", False), ("rejected", False), ("assessment_failed", False),
    ("authorization_not_created", False), ("something_new", True),
])
def test_only_a_governance_refusal_hands_the_grant_back(monkeypatch, status, consumed):
    monkeypatch.setattr(
        adapter_mod, "execute_governed_action", lambda *a, **k: {"status": status}
    )
    grant = authority_store.grant("create", "t", "alice")
    propose_and_govern(_proposal(grant.grant_id))
    assert authority_store.get(grant.grant_id).consumed is consumed


# --- the grant decides the domain ----------------------------------------------


def test_grant_is_not_valid_in_another_domain():
    homelab = authority_store.grant("create", "t", "alice")
    git = authority_store.grant("create", "t", "alice", operational_context="git")
    for grant, context in ((homelab, "git"), (git, "homelab")):
        out = propose_and_govern(_proposal(grant.grant_id, context))
        assert (out.decision, out.detail) == ("no_authority", "grant_scope_mismatch")
        assert authority_store.get(grant.grant_id).consumed is False


@pytest.mark.parametrize("context", ["docker", "module_change", "simulation", ""])
def test_adapter_names_are_not_domains(client, context):
    r = client.post("/agent/authority/grant", headers=ALICE, json={
        "operation": "create", "target": "t", "operational_context": context})
    assert r.json()["error"] == "invalid_operational_context"
    grant = authority_store.grant("create", "t", "alice", operational_context=context)
    assert propose_and_govern(_proposal(grant.grant_id, context)).decision == "invalid"
    assert preview_proposal(_proposal(None, context))["decision"] == "invalid_proposal"
    assert approval_service.approval_hold_storage.get_all() == []
    with pytest.raises(ValueError):
        _resolve_adapter_name(context)


def test_approver_sees_the_adapter_and_the_proposer(monkeypatch):
    notified = {}
    monkeypatch.setattr(adapter_mod, "notify_held", lambda **k: notified.update(k))
    grant = authority_store.grant("create", "t", "alice")
    propose_and_govern(_proposal(grant.grant_id), proposed_by="bot")
    [hold] = held_holds.open_holds_view()
    assert (hold["adapter_name"], hold["proposed_by"]) == ("simulation", "bot")
    assert "adapter 'simulation'" in notified["detail"]
