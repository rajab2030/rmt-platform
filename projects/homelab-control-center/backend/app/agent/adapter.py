"""RMT-CAP-05 (5A) -- ``propose_and_govern``: route an agent proposal through
the frozen Core's single governed boundary.

Flow:
  1. disabled gate (``AGENT_ENABLED``)
  2. authority claim (capability != authority; grant scoped + live), consumed
     atomically before the boundary so one grant admits one proposal
  3. T13 dependency-cascade escalation (may force ``requires_approval=True``)
  4. translate ``AgentProposal`` -> ``ActionRequest``
  5. ``execute_governed_action(...)`` -- the Core boundary, unchanged
  6. on ``executed``: above-Core Docker verification + Learn record
     on ``manual_approval_required``: Learn record; **never** auto-continued
  7. release the grant iff governance refused the proposal; an unknown
     outcome (exception) keeps it consumed

No new mutation path. No ``app/core/**`` change. The agent never calls an
adapter directly, never mints authorization, never continues a hold.
"""
import logging
import uuid

from app.core.intelligence.actions.models import ActionRequest
from app.core.intelligence.actions.service import execute_governed_action

from app.homelab.remediation import resolve_adapter_name, record_learning
from app.ops.verification import verify_executed_action
from app.ops.execution_evidence import record_failed_execution_evidence
from app.ops.logging_config import log_event
from app.ops.notifications import notify_held
from app.ops.separation import AGENT_DECISION_PREFIX, record_hold_provenance

from app.agent import loop_config
from app.agent.authority import authority_store
from app.agent.contract import (
    AGENT_OPERATIONAL_CONTEXTS,
    AgentOutcome,
    AgentProposal,
)
from app.agent.dependency_guard import escalate_for_dependency_cascade

logger = logging.getLogger("rmt.agent")

# Governance refused: nothing was executed or held, so the grant is handed back.
_REFUSED = {
    "assessment_failed", "policy_denied", "rejected", "authorization_not_created",
}


def _resolve_adapter_name(operational_context: str) -> str:
    """RMT-CAP-06 (C2/D-1): resolve the execution adapter for the proposal's
    domain instead of always routing through homelab/Docker.

    ``operational_context`` (``AgentIdentity``, MCR sect 5) is the domain the
    proposal belongs to -- one of ``AGENT_OPERATIONAL_CONTEXTS``, never an
    adapter name: naming ``docker`` here would override the configured runtime
    engine. ``"homelab"`` resolves from configuration; ``"git"`` falls back to
    ``"simulation"`` when that adapter is not registered.
    """
    if operational_context not in AGENT_OPERATIONAL_CONTEXTS:
        raise ValueError(f"unknown operational_context {operational_context!r}")
    if operational_context == "homelab":
        return resolve_adapter_name()
    from app.core.intelligence.execution.adapters.registry import (
        adapter_registry,
    )

    if adapter_registry.get(operational_context) is not None:
        return operational_context
    return "simulation"


def _log_outcome(outcome: AgentOutcome, *, operation: str, target: str) -> AgentOutcome:
    """O1: one structured line per agent proposal that reached the adapter."""
    log_event(
        logger,
        "agent_proposal_outcome",
        agent_id=outcome.proposal.identity.agent_id,
        operation=operation,
        target=target,
        decision=outcome.decision or None,
        governed_status=outcome.governed_status or None,
        approval_id=outcome.approval_id,
        execution_id=outcome.execution_id,
        escalated=outcome.escalated or None,
        verification_status=outcome.verification_status,
    )
    return outcome


def _default_requires_approval() -> bool:
    return loop_config.AGENT_DEFAULT_REQUIRES_APPROVAL


class Resolution:
    """RMT-CAP-07 (C3): the read-only resolution of a proposal, shared by
    ``propose_and_govern`` and ``app.agent.preview.preview_proposal`` so the
    two can never drift apart -- same authority check, same escalation check,
    same ``ActionRequest``. Building this has no side effect: the authority
    check never consumes, and constructing an ``ActionRequest`` is a plain
    model instantiation."""

    __slots__ = (
        "operation", "target", "auth_ok", "auth_reason",
        "escalate", "esc_reason", "action",
    )

    def __init__(self, operation, target, auth_ok, auth_reason, escalate, esc_reason, action):
        self.operation = operation
        self.target = target
        self.auth_ok = auth_ok
        self.auth_reason = auth_reason
        self.escalate = escalate
        self.esc_reason = esc_reason
        self.action = action


def resolve_proposal(proposal: AgentProposal) -> Resolution:
    operation = proposal.intent.mechanism.value
    target = proposal.intent.target

    auth_ok, auth_reason = authority_store.check(
        proposal.grant_id, operation, target, proposal.identity.operational_context
    )
    escalate, esc_reason = escalate_for_dependency_cascade(target, operation)
    requires_approval = escalate or _default_requires_approval()

    action = ActionRequest(
        decision_id=f"{AGENT_DECISION_PREFIX}{proposal.identity.agent_id}-{uuid.uuid4().hex[:8]}",
        component=target,
        action_type=proposal.intent.mechanism,
        reason=proposal.intent.reason or proposal.intent.goal,
        confidence=proposal.intent.confidence,
        requires_approval=requires_approval,
        expected_outcome=proposal.to_expected_outcome(),
    )
    return Resolution(operation, target, auth_ok, auth_reason, escalate, esc_reason, action)


def _rationale(proposal: AgentProposal) -> dict:
    """RMT-CAP-07 (C3): a structured rationale tied to the Learn evidence
    record -- today's record_learning call captured status/ids/confidence but
    never *why* the action was proposed."""
    return {
        "goal": proposal.intent.goal,
        "reason": proposal.intent.reason,
        "mechanism": proposal.intent.mechanism.value,
        "operational_context": proposal.identity.operational_context,
    }


def propose_and_govern(
    proposal: AgentProposal, proposed_by: str | None = None
) -> AgentOutcome:
    """``proposed_by`` is the authenticated caller (never request body text)."""
    if not loop_config.AGENT_ENABLED:
        return AgentOutcome(
            proposal=proposal,
            decision="disabled",
            detail="agent surface disabled (RMT_AGENT_ENABLED)",
        )

    context = proposal.identity.operational_context
    if context not in AGENT_OPERATIONAL_CONTEXTS:
        return AgentOutcome(
            proposal=proposal,
            decision="invalid",
            detail=f"unknown operational_context '{context}'",
        )

    resolution = resolve_proposal(proposal)
    operation, target = resolution.operation, resolution.target
    adapter_name = _resolve_adapter_name(context)

    claimed, auth_reason = authority_store.claim(
        proposal.grant_id, operation, target, context
    )
    if not claimed:
        return _log_outcome(
            AgentOutcome(
                proposal=proposal, decision="no_authority", detail=auth_reason
            ),
            operation=operation,
            target=target,
        )

    escalate, esc_reason = resolution.escalate, resolution.esc_reason
    action = resolution.action

    try:
        result = execute_governed_action(
            action, adapter_name=adapter_name
        )
    except Exception as exc:  # defensive: the surface must not 500
        return _log_outcome(
            AgentOutcome(
                proposal=proposal,
                decision="error",
                escalated=escalate,
                detail=repr(exc),
            ),
            operation=operation,
            target=target,
        )

    status = str(result.get("status", "unknown"))
    outcome = AgentOutcome(
        proposal=proposal,
        decision="",
        governed_status=status,
        escalated=escalate,
        detail=esc_reason or result.get("reason", "") or "",
    )

    if status in _REFUSED:
        authority_store.release(proposal.grant_id)

    if status == "manual_approval_required":
        outcome.decision = "escalated_hold" if escalate else "hold"
        outcome.approval_id = result.get("approval_id")
        # S3: remember who is behind this agent-raised hold so the approver
        # can be required to differ from the grantor / proposer.
        _grant = authority_store.get(proposal.grant_id)
        record_hold_provenance(
            outcome.approval_id,
            grant_id=proposal.grant_id,
            granted_by=_grant.granted_by if _grant else None,
            agent_id=proposal.identity.agent_id,
            proposed_by=proposed_by,
        )
        record_learning(
            target, result, confidence=proposal.intent.confidence,
            rationale=_rationale(proposal),
        )
        outcome.learn_recorded = True
        # O2: an agent-proposed action is awaiting human approval.
        notify_held(
            kind="agent_proposal",
            component=target,
            approval_id=result.get("approval_id"),
            detail=(
                f"{operation} via adapter '{adapter_name}': "
                f"{esc_reason or result.get('reason', '') or ''}"
            ),
            source="agent_adapter",
        )
        return _log_outcome(outcome, operation=operation, target=target)

    if status == "executed":
        outcome.decision = "allow"
        outcome.execution_id = result.get("execution_id")
        if result.get("success") and action.expected_outcome is not None:
            verification = verify_executed_action(
                result["execution_id"],
                adapter_name=adapter_name,
                operation=operation,
                target=target,
                expected=action.expected_outcome,
                action_id=action.action_id,
            )
            result["docker_verification_status"] = verification.status
            result["docker_verification_reason"] = verification.reason
            outcome.verification_status = verification.status
        elif not result.get("success"):
            # E3: adapter invoked and failed -> distinguishable evidence.
            failed = record_failed_execution_evidence(
                result,
                expected=action.expected_outcome,
                source="agent_adapter",
            )
            if failed is not None:
                result["docker_verification_status"] = failed.status
                outcome.verification_status = failed.status
        record_learning(
            target, result, confidence=proposal.intent.confidence,
            rationale=_rationale(proposal),
        )
        outcome.learn_recorded = True
        return _log_outcome(outcome, operation=operation, target=target)

    # policy_denied / authorization_not_created / rejected / unknown --
    # rejected before anything happened; grant left intact.
    outcome.decision = (
        "deny"
        if status in ("policy_denied", "authorization_not_created")
        else "rejected"
    )
    return _log_outcome(outcome, operation=operation, target=target)
