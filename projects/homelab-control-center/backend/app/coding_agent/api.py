"""RMT-CAP-10 HTTP surface (above-Core).

  POST /coding-agent/propose         -- the hook's call: a proposed command
  GET  /coding-agent/holds           -- list holds (``?status=`` filter)
  GET  /coding-agent/holds/{hold_id} -- single-hold poll
  POST /coding-agent/decide          -- operator decision on a held command

No LLM anywhere in the review path; evidence is real or absent, never
fabricated. Gated by ``RMT_CODING_AGENT_ENABLED`` (default off). No
``app/core/**`` change; no new mutation path -- this only decides whether a
shell command (or file edit) proposed by *this repository's own Claude Code
session* is allowed to run, via the project-scoped ``PreToolUse`` hook.

A new hold fires the same fail-open ``notify_held`` sink every other domain's
holds already use (``app/ops/notifications.py``) -- the hook only polls for
``RMT_CODING_AGENT_POLL_TIMEOUT_S`` before failing open, so a real alert
matters here more than most: a human who never sees the hold otherwise finds
out only after the command already went through unreviewed.
"""
import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel

from app.coding_agent import config as coding_agent_config
from app.coding_agent import risk_rules
from app.coding_agent.models import CommandHold
from app.coding_agent.review import assess
from app.coding_agent.store import command_hold_store
from app.ops import ops_config
from app.ops.auth import OperatorIdentity, _extract, require_operator
from app.ops.notifications import notify_held

router = APIRouter(prefix="/coding-agent", tags=["Coding Agent"])


def _disabled() -> HTTPException:
    return HTTPException(
        status_code=503,
        detail="coding-agent governance disabled (RMT_CODING_AGENT_ENABLED)",
    )


def _agent_name_for(presented: str | None) -> str | None:
    """Constant-time match of a presented credential against the agent
    tokens; the agent's name, or None."""
    if presented is None:
        return None
    matched: str | None = None
    for configured, name in coding_agent_config.agent_tokens().items():
        if hmac.compare_digest(presented, configured):
            matched = name
    return matched


def require_agent_or_operator(
    request: Request,
    authorization: str | None = Header(default=None),
    x_api_key: str | None = Header(default=None),
) -> OperatorIdentity:
    """Auth for the hook's two calls only (``/propose``, ``GET
    /holds/{id}``): an ``RMT_CODING_AGENT_TOKENS`` agent token, or an
    operator token. Everything else on this router stays operator-only."""
    try:
        auth_on = ops_config.auth_enabled()
    except RuntimeError:
        auth_on = False  # require_operator below answers the misconfig (503)
    if auth_on:
        name = _agent_name_for(_extract(authorization, x_api_key))
        if name is not None:
            try:
                request.state.principal = name
            except Exception:  # pragma: no cover
                pass
            return OperatorIdentity(name=name)
    return require_operator(request, authorization, x_api_key)


class ProposeBody(BaseModel):
    command: str
    cwd: str
    reason: str | None = None
    session_id: str | None = None
    # Set by the hook for Edit/Write/MultiEdit/NotebookEdit proposals; the
    # file path is classified against the file-edit rules instead of the
    # command rules. ``command`` then carries a readable "<Tool> <path>".
    file_path: str | None = None


class DecideBody(BaseModel):
    hold_id: str
    approved: bool


@router.post("/propose")
def propose(
    body: ProposeBody,
    operator: OperatorIdentity = Depends(require_agent_or_operator),
):
    """The hook's call. No rule match => auto-allow, no hold created, no
    evidence computed (zero cost on the common path). A match => a hold is
    created and its evidence + verdict returned for a human to review."""
    if not coding_agent_config.enabled():
        raise _disabled()

    if body.file_path is not None:
        match = risk_rules.classify_path(body.file_path)
        fail_closed = match is not None and match.rule.fail_closed
    else:
        match = risk_rules.classify(body.command, body.cwd)
        fail_closed = match is not None and risk_rules.fail_closed(
            body.command, body.cwd
        )
    if match is None:
        return {"decision": "auto_allow"}

    evidence, verdict = assess(match.rule, body.cwd)
    hold = CommandHold(
        command=body.command,
        cwd=body.cwd,
        reason=body.reason,
        session_id=body.session_id,
        risk_rule=match.rule.name,
        risk_level=match.rule.risk_level,
        evidence=evidence,
        verdict=verdict,
    )
    command_hold_store.create(hold)
    # O2-equivalent: a human is needed and the hook only polls for so long
    # (RMT_CODING_AGENT_POLL_TIMEOUT_S) before failing open -- a real alert
    # gives them a chance to act before that window closes, same fail-open
    # notification sink every other domain's holds already use.
    notify_held(
        kind="coding_agent_command",
        component=match.rule.name,
        approval_id=hold.hold_id,
        detail=f"{body.command!r} in {body.cwd} (verdict: {verdict})",
        source="coding_agent",
    )
    return {
        "decision": "hold",
        "hold_id": hold.hold_id,
        "review": {
            "risk_rule": hold.risk_rule,
            "risk_level": hold.risk_level,
            "evidence": [e.model_dump() for e in evidence],
            "verdict": verdict,
        },
        # The hook BLOCKS (instead of failing open) if this hold is not
        # decided in time.
        "fail_closed": fail_closed,
    }


@router.get("/holds")
def list_holds(
    status: str | None = None,
    operator: OperatorIdentity = Depends(require_operator),
):
    if not coding_agent_config.enabled():
        raise _disabled()
    holds = command_hold_store.all()
    if status is not None:
        holds = [h for h in holds if h.status == status]
    return {"holds": [h.model_dump() for h in holds]}


@router.get("/holds/{hold_id}")
def get_hold(
    hold_id: str,
    operator: OperatorIdentity = Depends(require_agent_or_operator),
):
    if not coding_agent_config.enabled():
        raise _disabled()
    hold = command_hold_store.get(hold_id)
    if hold is None:
        raise HTTPException(status_code=404, detail="hold not found")
    return hold.model_dump()


@router.post("/decide")
def decide(
    body: DecideBody,
    request: Request,
    operator: OperatorIdentity = Depends(require_operator),
):
    """The human decision. ``decided_by`` comes from the authenticated
    operator, not the request body -- same pattern ``/approve`` already
    established. The governed agent can never decide: a credential that is
    also an agent token, or an operator whose name is an agent name, is
    refused (403)."""
    if not coding_agent_config.enabled():
        raise _disabled()
    if ops_config.auth_enabled():
        presented = _extract(
            request.headers.get("authorization"), request.headers.get("x-api-key")
        )
        if (
            _agent_name_for(presented) is not None
            or operator.name in coding_agent_config.agent_names()
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="a coding-agent identity cannot decide holds",
            )
    hold = command_hold_store.get(body.hold_id)
    if hold is None:
        raise HTTPException(status_code=404, detail="hold not found")
    if hold.status != "pending":
        raise HTTPException(
            status_code=409, detail=f"hold already {hold.status}"
        )
    decided = command_hold_store.decide(
        body.hold_id, approved=body.approved, decided_by=operator.name
    )
    return decided.model_dump()
