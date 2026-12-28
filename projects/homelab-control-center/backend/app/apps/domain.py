"""Connects the application runtime to the frozen Core's extension points.

One governance domain (its own policy and risk evaluators), one execution
adapter and one read-only observer. Registered at startup only; the adapter
executes and never decides.
"""
from app.apps import runtime
from app.apps.config import AppSpec, load_apps
from app.core.intelligence.actions.assessment import assessment_registry
from app.core.intelligence.actions.policy import ActionPolicyResult
from app.core.intelligence.actions.simulation import ActionSimulationResult
from app.core.intelligence.execution.adapters.base import ExecutionAdapter
from app.core.intelligence.execution.adapters.registry import adapter_registry
from app.core.intelligence.execution.models import ExecutionRequest, ExecutionResult
from app.core.intelligence.verification.models import ObservedState
from app.ops.verification.registry import register_observer

GOVERNANCE_DOMAIN = "rmt.apps.v1"
ADAPTER_NAME = "systemd-user"

EXPECTED_STATE = {
    "start": runtime.RUNNING,
    "restart": runtime.RUNNING,
    "stop": runtime.STOPPED,
}

_apps: dict[str, AppSpec] = {}


def configured_apps() -> dict[str, AppSpec]:
    return dict(_apps)


def _bound_spec(app_id: str, parameters: dict) -> AppSpec | None:
    """The configured app, only if the instruction names its current unit."""
    spec = _apps.get(app_id)
    if spec is None or parameters != {"unit": spec.unit}:
        return None
    return spec


class AppPolicyEvaluator:
    evaluator_id = "rmt.apps.v1.policy"
    version = "1"

    def evaluate(self, action):
        spec = _bound_spec(action.component, action.parameters)
        if spec is None:
            return ActionPolicyResult(
                allowed=False,
                reason="Application is not in the configured list",
                requires_approval=False,
                evidence_references=("apps:not_configured",),
            )
        observed = runtime.observe(spec)
        evidence = (
            f"apps:config:{spec.app_id}",
            f"systemd:{spec.unit}:{observed.state}",
        )
        if observed.state in {runtime.UNKNOWN, runtime.NOT_INSTALLED}:
            return ActionPolicyResult(
                allowed=False,
                reason=f"Cannot act on an application in state "
                f"'{observed.state}': {observed.detail}",
                requires_approval=False,
                evidence_references=evidence,
            )
        return ActionPolicyResult(
            allowed=True,
            reason="Configured application, requested by an operator",
            requires_approval=False,
            evidence_references=evidence,
        )


class AppRiskEvaluator:
    evaluator_id = "rmt.apps.v1.risk"
    version = "1"

    _IMPACT = {
        "start": ("low", "The application becomes available"),
        "stop": ("medium", "People using the application are disconnected"),
        "restart": ("medium", "The application is unavailable for a short time"),
    }

    def evaluate(self, action):
        level, impact = self._IMPACT[action.action_type.value]
        return ActionSimulationResult(
            action_id=action.action_id,
            component=action.component,
            action_type=action.action_type.value,
            expected_impact=impact,
            risk_level=level,
            rollback_available=True,
            uncertainty="low: one configured service, state read before and after",
            recovery_semantics="run the opposite operation; no data is changed",
            evidence_references=(f"apps:config:{action.component}",),
        )


class SystemdUserAdapter(ExecutionAdapter):
    def supports(self, request: ExecutionRequest) -> bool:
        return (
            request.governance_domain == GOVERNANCE_DOMAIN
            and request.operation in runtime.OPERATIONS
            and _bound_spec(request.target, request.parameters) is not None
        )

    def execute(self, request: ExecutionRequest) -> ExecutionResult:
        spec = _bound_spec(request.target, request.parameters)
        try:
            if spec is None:
                raise runtime.RuntimeUnavailable("application is not configured")
            runtime.run(spec, request.operation)
        except Exception as exc:
            return ExecutionResult(
                execution_id=request.execution_id,
                status="failed",
                success=False,
                message=f"Execution failed: {exc}",
            )
        return ExecutionResult(
            execution_id=request.execution_id,
            status="completed",
            success=True,
            message=f"Execution completed: {request.operation} on {spec.name}",
            output={"action": request.operation, "unit": spec.unit},
        )


def _observer_factory(target: str):
    def observe():
        spec = _apps.get(target)
        if spec is None:
            return None
        observed = runtime.observe(spec)
        if observed.state == runtime.UNKNOWN:
            return None
        return ObservedState(target=target, state=observed.state, source=ADAPTER_NAME)

    return observe


def register_apps_domain() -> int:
    """Load the config and register the domain. Returns how many applications
    are managed; 0 means the feature is off and nothing was registered."""
    _apps.clear()
    _apps.update(load_apps())
    if not _apps:
        return 0
    if assessment_registry.get(GOVERNANCE_DOMAIN) is None:
        assessment_registry.register(
            domain=GOVERNANCE_DOMAIN,
            policy=AppPolicyEvaluator(),
            risk=AppRiskEvaluator(),
            operations=set(runtime.OPERATIONS),
            adapters={ADAPTER_NAME},
        )
    adapter_registry.register(ADAPTER_NAME, SystemdUserAdapter())
    for operation in runtime.OPERATIONS:
        register_observer(ADAPTER_NAME, operation, _observer_factory)
    return len(_apps)
