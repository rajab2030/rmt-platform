"""Application runtime: config boundary, lifecycle, honest state, evidence."""
import json
import os
import signal
import socket
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.apps import domain, runtime
from app.apps.config import AppsConfigError, load_apps, parse_apps
from app.core.intelligence.actions.models import ActionRequest, ActionType
from app.core.intelligence.actions.service import execute_governed_action
from app.core.intelligence.execution.adapters.registry import adapter_registry
from app.core.intelligence.verification.storage import verification_storage
from app.main import app
from app.ops import ratelimit

GOOD = {
    "name": "Demo",
    "unit": "demo.service",
    "health_url": "http://127.0.0.1:3999/",
}


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Host:
    """The fake systemd host holding one real web server as its app."""

    def __init__(self, root: Path, port: int):
        self.root, self.port = root, port
        self.unit = root / "demo.service.json"

    def data(self):
        return json.loads(self.unit.read_text())

    def set(self, **values):
        self.unit.write_text(json.dumps({**self.data(), **values}))

    def calls(self, *verbs):
        log = self.root / "calls.log"
        lines = log.read_text().splitlines() if log.exists() else []
        return [line for line in lines if line.split()[0] in verbs]


@pytest.fixture
def host(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    tool = bin_dir / "systemctl"
    source = Path(__file__).with_name("fake_systemctl.py").read_text()
    tool.write_text(source.replace("#!/usr/bin/env python3", f"#!{sys.executable}", 1))
    tool.chmod(0o755)
    port = _free_port()
    site = tmp_path / "site"
    site.mkdir()
    (tmp_path / "demo.service.json").write_text(
        json.dumps(
            {
                "cmd": [
                    sys.executable, "-m", "http.server", str(port),
                    "--bind", "127.0.0.1", "--directory", str(site),
                ]
            }
        )
    )
    config = tmp_path / "apps.toml"
    config.write_text(
        "[apps.demo]\n"
        'name = "Demo"\nunit = "demo.service"\n'
        f'health_url = "http://127.0.0.1:{port}/"\n'
    )
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("FAKE_SYSTEMD_DIR", str(tmp_path))
    monkeypatch.setenv("RMT_APPS_CONFIG", str(config))
    monkeypatch.setenv("RMT_VERIFY_OBSERVE_TIMEOUT_S", "10")
    ratelimit.reset()
    assert domain.register_apps_domain() == 1
    fake = Host(tmp_path, port)
    yield fake
    pid = fake.data().get("pid")
    if pid:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    monkeypatch.delenv("RMT_APPS_CONFIG")
    domain.register_apps_domain()


@pytest.fixture
def client():
    return TestClient(app)


def _state(client):
    return client.get("/apps").json()[0]["state"]


# --- lifecycle -----------------------------------------------------------


def test_start_stop_restart_are_executed_and_checked(host, client):
    assert _state(client) == "stopped"

    started = client.post("/apps/demo/start").json()
    assert started["success"] is True
    assert started["verification"] == "verified_success"
    assert started["app"]["state"] == "running"
    first = host.data()["pid"]

    restarted = client.post("/apps/demo/restart").json()
    assert restarted["verification"] == "verified_success"
    assert host.data()["pid"] != first

    stopped = client.post("/apps/demo/stop").json()
    assert stopped["verification"] == "verified_success"
    assert _state(client) == "stopped"

    record = verification_storage.get_all()[-1]
    assert record.execution_id == stopped["execution_id"]
    assert record.status == "verified_success"


def test_app_that_dies_outside_rmt_is_not_shown_as_healthy(host, client):
    client.post("/apps/demo/start")
    os.kill(host.data()["pid"], signal.SIGKILL)
    assert _state(client) == "failed"


def test_process_up_but_not_answering_is_not_running(host, client, monkeypatch):
    monkeypatch.setenv("RMT_VERIFY_OBSERVE_TIMEOUT_S", "0")
    host.set(cmd=[sys.executable, "-c", "import time; time.sleep(60)"])
    result = client.post("/apps/demo/start").json()
    assert result["success"] is True
    assert result["verification"] == "state_mismatch"
    assert result["app"]["state"] == "not_responding"


def test_error_page_is_not_healthy(host, client):
    client.post("/apps/demo/start")
    base = f"http://127.0.0.1:{host.port}"
    assert runtime.answers(f"{base}/")
    assert not runtime.answers(f"{base}/missing")


def test_failed_command_is_reported_with_evidence(host, client):
    host.set(refuse=True)
    result = client.post("/apps/demo/start").json()
    assert result["success"] is False
    assert "Job failed" in result["message"]
    record = verification_storage.get_by_execution_id(result["execution_id"])
    assert record.status == "adapter_execution_failed"


def test_restart_that_did_nothing_is_a_failure(host, client):
    client.post("/apps/demo/start")
    host.set(restart_is_noop=True)
    result = client.post("/apps/demo/restart").json()
    assert result["success"] is False


# --- nothing runs outside the list ---------------------------------------


def test_unknown_app_and_operation_are_refused(host, client):
    assert client.post("/apps/other/start").status_code == 404
    assert client.post("/apps/demo.service/stop").status_code == 404
    assert client.post("/apps/demo/disable").status_code == 422
    assert host.calls("start", "stop", "restart", "disable") == []


@pytest.mark.parametrize(
    "component, parameters",
    [("demo", {"unit": "sshd.service"}), ("other", {"unit": "demo.service"}), ("demo", {})],
)
def test_core_path_denies_an_instruction_for_another_unit(host, component, parameters):
    result = execute_governed_action(
        ActionRequest(
            decision_id="t",
            governance_domain=domain.GOVERNANCE_DOMAIN,
            component=component,
            action_type=ActionType.STOP,
            reason="t",
            confidence=100,
            requires_approval=False,
            parameters=parameters,
        ),
        adapter_name=domain.ADAPTER_NAME,
    )
    assert result["status"] == "policy_denied"
    assert host.calls("stop") == []


def test_uninstalled_or_unreadable_app_is_never_acted_on(host, client):
    (host.root / "broken").touch()
    assert _state(client) == "unknown"
    assert client.post("/apps/demo/start").json()["status"] == "policy_denied"
    (host.root / "broken").unlink()
    host.unit.rename(host.root / "away")
    assert _state(client) == "not_installed"
    assert client.post("/apps/demo/start").json()["status"] == "policy_denied"
    (host.root / "away").rename(host.unit)
    assert host.calls("start") == []


def test_every_route_needs_the_operator_token(host, client, monkeypatch):
    monkeypatch.setenv("RMT_AUTH_ENABLED", "true")
    monkeypatch.setenv("RMT_OPERATOR_TOKENS", "owner:s3cret-token-value")
    assert client.get("/apps").status_code == 401
    assert client.post("/apps/demo/start").status_code == 401
    assert host.calls("start") == []
    ok = client.get("/apps", headers={"X-API-Key": "s3cret-token-value"})
    assert ok.status_code == 200
    assert client.get("/apps/ui").status_code == 200


# --- no container engine --------------------------------------------------


def test_works_with_docker_unreachable(host, client, monkeypatch):
    monkeypatch.setenv("DOCKER_HOST", "unix:///nonexistent/docker.sock")
    monkeypatch.setattr("app.docker_api._client", None)
    assert client.get("/containers").status_code == 503
    assert client.post("/apps/demo/start").json()["verification"] == "verified_success"


# --- config ----------------------------------------------------------------


def test_off_by_default(monkeypatch, client):
    monkeypatch.delenv("RMT_APPS_CONFIG", raising=False)
    assert domain.register_apps_domain() == 0
    assert client.get("/apps").json() == []
    assert client.post("/apps/demo/start").status_code == 404


@pytest.mark.parametrize(
    "change",
    [
        {"unit": "../x.service"},
        {"unit": "-H.service"},
        {"unit": "demo"},
        {"unit": "demo.service; reboot"},
        {"unit": "rmt-control-center.service"},
        {"health_url": "http://example.com/"},
        {"health_url": "file:///etc/passwd"},
        {"health_url": "http://127.0.0.1:notaport/"},
        {"url": "javascript:alert(1)"},
        {"name": ""},
        {"name": 5},
        {"extra": "x"},
    ],
)
def test_invalid_config_is_refused(change):
    with pytest.raises(AppsConfigError):
        parse_apps({"apps": {"demo": {**GOOD, **change}}})


def test_other_invalid_configs(monkeypatch, tmp_path):
    for data in ({}, {"apps": {}}, {"apps": {"Bad Id": GOOD}}, {"apps": {"a": GOOD}, "x": 1}):
        with pytest.raises(AppsConfigError):
            parse_apps(data)
    with pytest.raises(AppsConfigError):
        parse_apps({"apps": {"a": GOOD, "b": GOOD}})
    monkeypatch.setenv("RMT_APPS_CONFIG", str(tmp_path / "missing.toml"))
    with pytest.raises(AppsConfigError):
        load_apps()


def test_example_config_is_valid(monkeypatch):
    example = Path(__file__).parents[3] / "config" / "apps.example.toml"
    monkeypatch.setenv("RMT_APPS_CONFIG", str(example))
    assert set(load_apps()) == {"parlez"}


def test_adapter_is_registered_in_its_own_domain_only(host):
    assert adapter_registry.get(domain.ADAPTER_NAME) is not None
    result = execute_governed_action(
        ActionRequest(
            decision_id="t", component="demo", action_type=ActionType.START,
            reason="t", confidence=100, requires_approval=False,
            parameters={"unit": "demo.service"},
        ),
        adapter_name=domain.ADAPTER_NAME,
    )
    assert result["status"] == "assessment_failed"
    assert host.calls("start") == []
