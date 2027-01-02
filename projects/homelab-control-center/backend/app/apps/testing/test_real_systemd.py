"""The same lifecycle against the real ``systemctl --user``.

Skipped when this host has no systemd user manager. It creates one throwaway
unit in the user's runtime directory (gone after a reboot) and removes it.
"""
import os
import shutil
import signal
import socket
import subprocess
import sys
import urllib.request
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.apps import domain
from app.main import app
from app.ops import ratelimit


def _user_manager_available() -> bool:
    os.environ.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    if shutil.which("systemctl") is None:
        return False
    try:
        proc = subprocess.run(
            ["systemctl", "--user", "show-environment"], capture_output=True, timeout=10
        )
    except subprocess.TimeoutExpired:
        return False
    return proc.returncode == 0


pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(not _user_manager_available(), reason="no systemd user manager"),
]


def _systemctl(*args):
    return subprocess.run(
        ["systemctl", "--user", *args], check=True, capture_output=True, text=True
    ).stdout


def test_real_service_lifecycle_without_docker(tmp_path, monkeypatch):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    unit = f"appcheck-{uuid.uuid4().hex[:8]}.service"
    unit_dir = Path(os.environ["XDG_RUNTIME_DIR"]) / "systemd" / "user"
    unit_dir.mkdir(parents=True, exist_ok=True)
    unit_file = unit_dir / unit
    unit_file.write_text(
        "[Service]\n"
        f"ExecStart={sys.executable} -m http.server {port} --bind 127.0.0.1\n"
    )
    config = tmp_path / "apps.toml"
    config.write_text(
        f'[apps.demo]\nname = "Demo"\nunit = "{unit}"\n'
        f'health_url = "http://127.0.0.1:{port}/"\n'
    )
    monkeypatch.setenv("RMT_APPS_CONFIG", str(config))
    monkeypatch.setenv("RMT_VERIFY_OBSERVE_TIMEOUT_S", "15")
    monkeypatch.setenv("DOCKER_HOST", "unix:///nonexistent/docker.sock")
    ratelimit.reset()
    client = TestClient(app)
    try:
        _systemctl("daemon-reload")
        domain.register_apps_domain()
        assert client.get("/apps").json()[0]["state"] == "stopped"
        for operation, state in (("start", "running"), ("restart", "running")):
            result = client.post(f"/apps/demo/{operation}").json()
            assert result["verification"] == "verified_success", result
            assert result["app"]["state"] == state
        pid = int(_systemctl("show", "--property=MainPID", "--value", unit))
        os.kill(pid, signal.SIGKILL)
        assert client.get("/apps").json()[0]["state"] in {"failed", "not_responding"}
        client.post("/apps/demo/start")
        result = client.post("/apps/demo/stop").json()
        assert result["verification"] == "verified_success", result
        assert client.get("/apps").json()[0]["state"] == "stopped"
    finally:
        subprocess.run(["systemctl", "--user", "stop", unit], check=False)
        unit_file.unlink(missing_ok=True)
        subprocess.run(["systemctl", "--user", "reset-failed", unit], check=False,
                       capture_output=True)
        _systemctl("daemon-reload")
        monkeypatch.delenv("RMT_APPS_CONFIG")
        domain.register_apps_domain()


def test_real_service_with_a_missing_program_says_so(tmp_path, monkeypatch):
    unit = f"appcheck-{uuid.uuid4().hex[:8]}.service"
    unit_dir = Path(os.environ["XDG_RUNTIME_DIR"]) / "systemd" / "user"
    unit_dir.mkdir(parents=True, exist_ok=True)
    unit_file = unit_dir / unit
    unit_file.write_text(
        "[Service]\nExecStart=/nonexistent/node server.js\n"
        "Restart=always\nRestartSec=30\n[Install]\nWantedBy=default.target\n"
    )
    config = tmp_path / "apps.toml"
    config.write_text(
        f'[apps.demo]\nname = "Demo"\nunit = "{unit}"\n'
        'health_url = "http://127.0.0.1:9/"\n'
    )
    monkeypatch.setenv("RMT_APPS_CONFIG", str(config))
    monkeypatch.setenv("RMT_VERIFY_OBSERVE_TIMEOUT_S", "3")
    ratelimit.reset()
    client = TestClient(app)
    try:
        _systemctl("daemon-reload")
        domain.register_apps_domain()
        client.post("/apps/demo/start")
        shown = client.get("/apps").json()[0]
        assert shown["state"] == "failed", shown
        assert shown["retrying"] is True
        assert shown["reason"] == {"code": "program_missing", "value": "/nonexistent/node"}
        assert shown["warnings"] == [{"code": "autostart_off", "value": unit}]

        stopped = client.post("/apps/demo/stop").json()
        assert stopped["verification"] == "verified_success", stopped
    finally:
        subprocess.run(["systemctl", "--user", "stop", unit], check=False)
        unit_file.unlink(missing_ok=True)
        subprocess.run(["systemctl", "--user", "reset-failed", unit], check=False,
                       capture_output=True)
        _systemctl("daemon-reload")
        monkeypatch.delenv("RMT_APPS_CONFIG")
        domain.register_apps_domain()


@pytest.mark.skipif(
    os.environ.get("GITHUB_ACTIONS") != "true",
    reason="installs a real background service; only on throwaway CI machines",
)
def test_launcher_installs_a_working_background_service():
    launcher = Path(__file__).parents[6] / "tools" / "apps" / "rmt-apps.sh"
    env = {**os.environ, "RMT_APPS_PORT": "18877"}
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    page = "http://127.0.0.1:18877/apps/ui"

    def run(command):
        return subprocess.run(
            [str(launcher), command], env=env, capture_output=True, text=True, timeout=300
        )

    try:
        for _ in range(2):  # a second install restarts it cleanly
            result = run("install")
            assert result.returncode == 0, result.stdout + result.stderr
            assert opener.open(page, timeout=5).status == 200
        assert _systemctl("is-enabled", "rmt-apps.service").strip() == "enabled"

        # The service itself must be able to ask systemd about applications.
        request = urllib.request.Request(
            "http://127.0.0.1:18877/apps", headers={"X-API-Key": run("key").stdout.strip()}
        )
        assert '"not_installed"' in opener.open(request, timeout=10).read().decode()
    finally:
        removed = run("uninstall")
    assert removed.returncode == 0, removed.stderr
    with pytest.raises(OSError):
        opener.open(page, timeout=2)
