"""One operator request -> one governed action -> one checked result."""
from threading import Lock

from app.apps import runtime
from app.apps.config import AppSpec
from app.apps.domain import (
    ADAPTER_NAME,
    EXPECTED_STATE,
    GOVERNANCE_DOMAIN,
    configured_apps,
)
from app.apps.warnings import warnings_for
from app.core.intelligence.actions.models import ActionRequest, ActionType
from app.core.intelligence.actions.service import execute_governed_action
from app.core.intelligence.verification.models import ExpectedOutcome
from app.ops.execution_evidence import record_failed_execution_evidence
from app.ops.verification import verify_executed_action

# One operation at a time, so a check always describes its own operation.
_operation_lock = Lock()


def describe(spec: AppSpec) -> dict:
    observed = runtime.observe(spec)
    return {
        "id": spec.app_id,
        "name": spec.name,
        "runtime": ADAPTER_NAME,
        "url": spec.url,
        **observed.public(),
        "warnings": warnings_for(spec, observed),
    }


def list_apps() -> list[dict]:
    return [describe(spec) for spec in configured_apps().values()]


def operate(app_id: str, operation: str, operator_name: str) -> dict | None:
    """None when the application is not configured."""
    spec = configured_apps().get(app_id)
    if spec is None:
        return None
    action = ActionRequest(
        decision_id=f"operator-{operator_name}-{operation}",
        governance_domain=GOVERNANCE_DOMAIN,
        component=app_id,
        action_type=ActionType(operation),
        reason=f"Operator {operator_name} requested {operation} on {spec.name}",
        confidence=100,
        requires_approval=False,
        parameters={"unit": spec.unit},
        expected_outcome=ExpectedOutcome(
            target=app_id,
            operation=operation,
            expected_state=EXPECTED_STATE[operation],
        ),
    )
    with _operation_lock:
        result = execute_governed_action(action, adapter_name=ADAPTER_NAME)
        record_failed_execution_evidence(
            result, expected=action.expected_outcome, source="apps"
        )
        verification = None
        if result.get("status") == "executed" and result.get("success"):
            verification = verify_executed_action(
                result["execution_id"],
                adapter_name=ADAPTER_NAME,
                operation=operation,
                target=app_id,
                expected=action.expected_outcome,
                action_id=action.action_id,
            ).status
        return {
            "status": result.get("status"),
            "success": bool(result.get("success")),
            "message": result.get("message") or result.get("reason") or "",
            "verification": verification,
            "action_id": action.action_id,
            "execution_id": result.get("execution_id"),
            "app": describe(spec),
        }
