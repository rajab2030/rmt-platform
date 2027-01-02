"""The systemd user-service runtime: read state, and run one fixed command.

Only ``systemctl --user`` is used, so RMT needs no root access and no
container engine. Commands are argument lists, never shell strings.
"""
import http.client
import json
import os
import re
import subprocess
from dataclasses import dataclass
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


# Exit codes systemd itself uses when it could not even start the program.
_EXIT_CHDIR = 200
_EXIT_EXEC = 203
_EXIT_COMMAND_NOT_FOUND = 127  # the shell's and npx's "command not found"


class RuntimeUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class Reason:
    """Why an app is not running: a code the page puts into plain words, and
    the one fact that goes with it."""

    code: str
    value: str = ""


@dataclass(frozen=True)
class AppState:
    state: str
    detail: str = ""
    since: str = ""
    reason: Reason | None = None
    retrying: bool = False  # it keeps failing and systemd keeps restarting it
    invocation_id: str = ""
    unit_file_state: str = ""

    def public(self) -> dict:
        return {
            "state": self.state,
            "detail": self.detail,
            "since": self.since,
            "reason": vars(self.reason) if self.reason else None,
            "retrying": self.retrying,
        }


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


def show(unit: str, *properties: str) -> dict[str, str]:
    """Read unit properties. Raises RuntimeUnavailable when it cannot."""
    proc = _systemctl(
        "show", f"--property={','.join(properties)}", "--", unit, timeout=_QUERY_TIMEOUT_S
    )
    if proc.returncode != 0:
        raise RuntimeUnavailable(proc.stderr.strip() or "systemctl failed")
    return dict(line.split("=", 1) for line in proc.stdout.splitlines() if "=" in line)


def _named_problem(body: bytes) -> str:
    """The part an app says is down: {"problem": "database"}."""
    try:
        problem = json.loads(body)["problem"]
    except (ValueError, KeyError, TypeError):
        return ""
    return problem[:80] if isinstance(problem, str) else ""


def health_problem(health_url: str) -> Reason | None:
    """None when the app answers its health address without an error status.
    Asks this machine directly: no proxy, and redirects are not followed."""
    parts = urlsplit(health_url)
    connection = http.client.HTTPConnection(
        parts.hostname, parts.port or 80, timeout=_HEALTH_TIMEOUT_S
    )
    try:
        path = parts.path or "/"
        connection.request("GET", f"{path}?{parts.query}" if parts.query else path)
        response = connection.getresponse()
        if response.status < 400:
            return None
        problem = _named_problem(response.read(2000))
        if problem:
            return Reason("app_problem", problem)
        return Reason("error_page", str(response.status))
    except (OSError, http.client.HTTPException):
        return Reason("no_answer")
    finally:
        connection.close()


def _failure_reason(props: dict[str, str]) -> Reason:
    result, status = props.get("Result", ""), props.get("ExecMainStatus", "")
    if result == "oom-kill":
        return Reason("out_of_memory")
    if result == "timeout":
        return Reason("timeout")
    if result in {"signal", "core-dump", "watchdog"}:
        return Reason("crashed")
    if result == "resources":
        return Reason("setup_file_missing")
    if status == str(_EXIT_EXEC):
        commands = f"{props.get('ExecStartPre', '')} {props.get('ExecStart', '')}"
        for path in re.findall(r"path=(.+?) ;", commands):
            if not os.path.exists(path):
                return Reason("program_missing", path)
        return Reason("cannot_run")
    if status == str(_EXIT_CHDIR):
        return Reason("folder_missing", props.get("WorkingDirectory", "").lstrip("!-"))
    if status == str(_EXIT_COMMAND_NOT_FOUND):
        return Reason("program_missing")
    return Reason("exit_code", status)


def observe(spec: AppSpec) -> AppState:
    """What is true right now. Never raises; unknown stays unknown."""
    try:
        props = show(
            spec.unit,
            "LoadState", "ActiveState", "SubState", "StateChangeTimestamp",
            "InvocationID", "Result", "UnitFileState", "ExecMainStatus",
            "ExecStartPre", "ExecStart", "WorkingDirectory",
        )
    except RuntimeUnavailable as exc:
        return AppState(UNKNOWN, str(exc))

    def result(
        state: str, detail: str = "", reason: Reason | None = None, retrying: bool = False
    ) -> AppState:
        return AppState(
            state, detail, props.get("StateChangeTimestamp", ""), reason, retrying,
            props.get("InvocationID", ""), props.get("UnitFileState", ""),
        )

    def failed(retrying: bool) -> AppState:
        return result(
            FAILED,
            f"ended with: {props.get('Result', 'unknown')}",
            _failure_reason(props),
            retrying,
        )

    load, active = props.get("LoadState"), props.get("ActiveState")
    if load == "not-found":
        return result(NOT_INSTALLED, f"{spec.unit} is not installed")
    if load != "loaded":
        return result(UNKNOWN, f"unit load state: {load}")
    if active in {"active", "reloading"}:
        problem = health_problem(spec.health_url)
        if problem is None:
            return result(RUNNING)
        return result(NOT_RESPONDING, f"not healthy at {spec.health_url}", problem)
    if active == "activating":
        # Waiting to try again after a failure is not "starting".
        if props.get("SubState") == "auto-restart":
            return failed(retrying=True)
        return result(STARTING, props.get("SubState", ""))
    if active == "deactivating":
        return result(STOPPING)
    if active == "inactive":
        return result(STOPPED)
    if active == "failed":
        return failed(retrying=False)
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
