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
