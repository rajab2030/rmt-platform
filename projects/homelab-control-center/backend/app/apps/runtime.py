"""The systemd user-service runtime: read state, and run one fixed command.

Only ``systemctl --user`` is used, so RMT needs no root access and no
container engine. Commands are argument lists, never shell strings.
"""
import http.client
import subprocess
from dataclasses import asdict, dataclass
from urllib.parse import urlsplit

from app.apps.config import AppSpec

OPERATIONS = ("start", "stop", "restart")

# States shown to the operator.
RUNNING = "running"              # process up and the app answers
NOT_RESPONDING = "not_responding"  # process up, the app does not answer
STARTING = "starting"
STOPPING = "stopping"
STOPPED = "stopped"
FAILED = "failed"                # the process ended with an error
NOT_INSTALLED = "not_installed"  # systemd does not know the unit
UNKNOWN = "unknown"              # RMT could not look; never shown as healthy

_QUERY_TIMEOUT_S = 10
_COMMAND_TIMEOUT_S = 100
_HEALTH_TIMEOUT_S = 3


class RuntimeUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class AppState:
    state: str
    detail: str = ""
    since: str = ""
    invocation_id: str = ""

    def public(self) -> dict:
        data = asdict(self)
        data.pop("invocation_id")
        return data


def _systemctl(*args: str, timeout: int) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            ["systemctl", "--user", "--no-pager", *args],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError as exc:
        raise RuntimeUnavailable("systemctl is not installed") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeUnavailable("systemctl did not answer in time") from exc


def answers(health_url: str) -> bool:
    """True when the app answers its health address without an error status.
    Asks this machine directly: no proxy, and redirects are not followed."""
    parts = urlsplit(health_url)
    connection = http.client.HTTPConnection(
        parts.hostname, parts.port or 80, timeout=_HEALTH_TIMEOUT_S
    )
    try:
        path = parts.path or "/"
        connection.request("GET", f"{path}?{parts.query}" if parts.query else path)
        return connection.getresponse().status < 400
    except (OSError, http.client.HTTPException):
        return False
    finally:
        connection.close()


def observe(spec: AppSpec) -> AppState:
    """What is true right now. Never raises; unknown stays unknown."""
    try:
        proc = _systemctl(
            "show",
            "--property=LoadState,ActiveState,SubState,StateChangeTimestamp,InvocationID,Result",
            "--",
            spec.unit,
            timeout=_QUERY_TIMEOUT_S,
        )
    except RuntimeUnavailable as exc:
        return AppState(UNKNOWN, str(exc))
    if proc.returncode != 0:
        return AppState(UNKNOWN, proc.stderr.strip() or "systemctl failed")

    props = dict(
        line.split("=", 1) for line in proc.stdout.splitlines() if "=" in line
    )
    since = props.get("StateChangeTimestamp", "")
    invocation = props.get("InvocationID", "")

    def result(state: str, detail: str = "") -> AppState:
        return AppState(state, detail, since, invocation)

    load, active = props.get("LoadState"), props.get("ActiveState")
    if load == "not-found":
        return result(NOT_INSTALLED, f"{spec.unit} is not installed")
    if load != "loaded":
        return result(UNKNOWN, f"unit load state: {load}")
    if active in {"active", "reloading"}:
        if answers(spec.health_url):
            return result(RUNNING)
        return result(NOT_RESPONDING, f"no answer from {spec.health_url}")
    if active == "activating":
        return result(STARTING, props.get("SubState", ""))
    if active == "deactivating":
        return result(STOPPING)
    if active == "inactive":
        return result(STOPPED)
    if active == "failed":
        return result(FAILED, f"ended with: {props.get('Result', 'unknown')}")
    return result(UNKNOWN, f"unit active state: {active}")


def run(spec: AppSpec, operation: str) -> None:
    """Run one operation. Raises RuntimeUnavailable when it did not succeed."""
    if operation not in OPERATIONS:
        raise ValueError(f"unsupported operation {operation!r}")
    before = observe(spec).invocation_id
    proc = _systemctl(operation, "--", spec.unit, timeout=_COMMAND_TIMEOUT_S)
    if proc.returncode != 0:
        raise RuntimeUnavailable(
            proc.stderr.strip() or f"systemctl {operation} failed"
        )
    # "running" alone cannot show that a restart happened; a new systemd
    # invocation can.
    if operation == "restart" and before and observe(spec).invocation_id == before:
        raise RuntimeUnavailable("the service was not actually restarted")
