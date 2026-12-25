"""RMT-CAP-05 (5A) HTTP surface (above-Core).

  POST /agent/authority/grant  -- operator grants the agent a scoped,
                                  single-use, time-limited authority
  POST /agent/act              -- agent submits a proposal -> governed lifecycle
  GET  /agent/status           -- read-only: flags, active grants, last outcome
  GET  /agent/authority        -- read-only: current active grants

Authentication is per route: the ``/act*`` routes accept a propose-only
``RMT_AGENT_TOKENS`` token or an operator token; everything else is
operator-only, so an agent holding its own token cannot grant or approve.

Granting authority is an operator action (capability != authority). Every
``/agent/act`` proposal still passes full policy / risk / approval; a held
proposal is never auto-continued here.
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.intelligence.actions.models import ActionType

from app.ops.auth import OperatorIdentity, require_operator, require_proposer
from app.ops.ratelimit import rate_limit_agent, rate_limit_proposer
from app.ops.separation import separation_enabled
from app.agent import loop_config
from app.agent.authority import authority_store
from app.agent.contract import (
    AGENT_OPERATIONAL_CONTEXTS,
    AgentIdentity,
    AgentIntent,
    AgentProposal,
)
from app.agent.adapter import propose_and_govern
from app.agent.preview import preview_proposal
from app.agent.dependency_guard import dependency_view
from app.agent.llm_agent import LlmAgent, LlmProposalError


router = APIRouter(prefix="/agent", tags=["Agent"])

_last_outcome: dict = {"value": None}


class GrantBody(BaseModel):
    operation: str
    target: str
    granted_by: str | None = None  # deprecated: identity comes from auth
    ttl_seconds: int | None = None
    # The domain the grant is valid in; a proposal must name the same one.
    operational_context: str = "homelab"


class ProposeBody(BaseModel):
    agent_id: str
    goal: str
    target: str
    mechanism: str
    reason: str = ""
    confidence: int = 0
    expected_state: str = "running"
    grant_id: str | None = None
    # RMT-CAP-06 (C2/D-1): which domain this proposal targets, resolved to an
    # execution adapter by propose_and_govern. Default preserves every
    # existing caller's behavior unchanged.
    operational_context: str = "homelab"


class LlmActBody(BaseModel):
    goal: str
    grant_id: str | None = None


@router.post("/authority/grant", dependencies=[Depends(rate_limit_agent)])
def grant_authority(
    body: GrantBody,
    operator: OperatorIdentity = Depends(require_operator),
):
    """Operator action: issue a scoped, single-use, time-limited grant.

    The granting identity is the authenticated operator; any ``granted_by`` in
    the body is ignored (kept only for transitional compatibility).
    """
    try:
        ActionType(body.operation)
    except ValueError:
        return {
            "error": "invalid_operation",
            "detail": f"unknown operation '{body.operation}'",
        }
    if body.operational_context not in AGENT_OPERATIONAL_CONTEXTS:
        return {
            "error": "invalid_operational_context",
            "detail": f"unknown operational_context '{body.operational_context}'",
        }
    g = authority_store.grant(
        operation=body.operation,
        target=body.target,
        granted_by=operator.name,
        ttl_seconds=body.ttl_seconds,
        operational_context=body.operational_context,
    )
    return g.as_dict()


def _proposal_from_body(
    body: ProposeBody, caller: OperatorIdentity
) -> AgentProposal:
    """Shared by /act and /act/preview so the two can never resolve a
    proposal differently. Raises ValueError for an unknown mechanism -- the
    caller decides the decision string for that case. An agent token's own name
    is the agent id; the body cannot claim another one."""
    mechanism = ActionType(body.mechanism)
    return AgentProposal(
        identity=AgentIdentity(
            agent_id=caller.name if caller.is_agent else body.agent_id,
            operational_context=body.operational_context,
        ),
        intent=AgentIntent(
            goal=body.goal,
            target=body.target,
            mechanism=mechanism,
            reason=body.reason,
            confidence=body.confidence,
        ),
        expected_state=body.expected_state,
        grant_id=body.grant_id,
    )


@router.post("/act", dependencies=[Depends(rate_limit_proposer)])
def act(
    body: ProposeBody,
    caller: OperatorIdentity = Depends(require_proposer),
):
    """Agent proposes a consequential action -> governed lifecycle."""
    try:
        proposal = _proposal_from_body(body, caller)
    except ValueError:
        return {
            "decision": "invalid",
            "detail": f"unknown mechanism '{body.mechanism}'",
        }

    payload = propose_and_govern(proposal, proposed_by=caller.name).as_dict()
    _last_outcome["value"] = payload
    return payload


@router.post("/act/preview", dependencies=[Depends(rate_limit_proposer)])
def act_preview(
    body: ProposeBody,
    caller: OperatorIdentity = Depends(require_proposer),
):
    """RMT-CAP-07 (C3): resolve a proposal to its concrete action + predicted
    governed outcome -- no hold, no grant consumed, no evidence written. Same
    auth as /act (still reveals policy/risk internals about a proposal)."""
    try:
        proposal = _proposal_from_body(body, caller)
    except ValueError:
        return {
            "decision": "invalid_proposal",
            "detail": f"unknown mechanism '{body.mechanism}'",
        }

    return preview_proposal(proposal)


@router.post("/act/llm", dependencies=[Depends(rate_limit_proposer)])
def act_llm(
    body: LlmActBody,
    caller: OperatorIdentity = Depends(require_proposer),
):
    """5B: an LLM turns a natural-language goal into a proposal, then the
    proposal runs the identical 5A governed path (authority -> T13 ->
    governance -> human approval). The LLM never executes anything."""
    if not loop_config.AGENT_LLM_ENABLED:
        return {
            "decision": "llm_disabled",
            "detail": "LLM agent disabled (RMT_AGENT_LLM_ENABLED)",
        }

    try:
        from app.core.observability.service import (
            get_current_container_metrics,
        )

        observations = get_current_container_metrics()
    except Exception:
        observations = []

    try:
        proposal = LlmAgent().propose(
            body.goal, observations, grant_id=body.grant_id
        )
    except LlmProposalError as exc:
        payload = {
            "decision": exc.reason,
            "detail": exc.detail,
            "goal": body.goal,
        }
        _last_outcome["value"] = payload
        return payload

    payload = propose_and_govern(proposal, proposed_by=caller.name).as_dict()
    _last_outcome["value"] = payload
    return payload


@router.get("/status", dependencies=[Depends(require_operator)])
def status():
    return {
        "enabled": loop_config.AGENT_ENABLED,
        "default_requires_approval": loop_config.AGENT_DEFAULT_REQUIRES_APPROVAL,
        "dependency_escalation": loop_config.AGENT_DEPENDENCY_ESCALATION,
        "dependency_map": dependency_view(),
        "separation_of_duties": separation_enabled(),
        "llm": {
            "enabled": loop_config.AGENT_LLM_ENABLED,
            "model": loop_config.AGENT_LLM_MODEL,
            "host": loop_config.AGENT_LLM_HOST,
        },
        "active_grants": len(authority_store.list_active()),
        "last_outcome": _last_outcome["value"],
    }


@router.get("/authority", dependencies=[Depends(require_operator)])
def authority():
    return {
        "active_grants": [g.as_dict() for g in authority_store.list_active()]
    }
