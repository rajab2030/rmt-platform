"""The real PreToolUse hook script, run as a subprocess against a stub
backend: what it proposes, how it exits, and that every fail-open is logged."""
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[6] / ".claude" / "hooks" / "coding_agent_guard.py"

pytestmark = pytest.mark.skipif(not HOOK.exists(), reason="hook script not in this checkout")


class _Stub:
    """Minimal backend: answers /propose with ``propose`` and every hold poll
    with ``hold``; records the proposed bodies. ``hold`` may be a list: polls
    take its entries in order (the last one repeats), and a ``None`` entry
    answers that poll with HTTP 500, i.e. one failed poll."""

    def __init__(self, propose, hold=None):
        self.propose, self.hold, self.bodies = propose, hold, []
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, obj):
                if obj is None:
                    self.send_response(500)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                data = json.dumps(obj).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                stub.bodies.append(json.loads(self.rfile.read(length)))
                self._send(stub.propose)

            def do_GET(self):
                if isinstance(stub.hold, list):
                    self._send(stub.hold.pop(0) if len(stub.hold) > 1 else stub.hold[0])
                else:
                    self._send(stub.hold)

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()


@pytest.fixture
def run_hook(tmp_path):
    log = tmp_path / "state" / "fail_open.jsonl"

    def run(payload, url="http://127.0.0.1:9", timeout_s="5", raw=None, grace_s="30"):
        env = {
            **os.environ,
            "RMT_CODING_AGENT_URL": url,
            "RMT_CODING_AGENT_POLL_TIMEOUT_S": timeout_s,
            "RMT_CODING_AGENT_POLL_UNREACHABLE_S": grace_s,
            "RMT_CODING_AGENT_FAIL_OPEN_LOG": str(log),
        }
        env.pop("RMT_CODING_AGENT_TOKEN", None)
        proc = subprocess.run(
            [sys.executable, str(HOOK)],
            input=raw if raw is not None else json.dumps(payload),
            capture_output=True, text=True, env=env, timeout=30,
        )
        events = [json.loads(line) for line in log.read_text().splitlines()] if log.is_file() else []
        return proc, events

    run.log = log
    return run


def _bash(command, cwd="/tmp"):
    return {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd, "session_id": "s1"}


def test_backend_unreachable_fails_open_and_is_logged(run_hook):
    proc, events = run_hook(_bash("git reset --hard"))
    assert proc.returncode == 0
    assert "failing open" in proc.stderr
    assert len(events) == 1
    assert events[0]["reason"] == "backend unreachable"
    assert events[0]["tool"] == "Bash"
    assert events[0]["target"] == "git reset --hard"
    assert events[0]["session_id"] == "s1"
    assert oct(run_hook.log.stat().st_mode & 0o777) == "0o600"


def test_unparseable_input_fails_open_and_is_logged(run_hook):
    proc, events = run_hook(None, raw="not json")
    assert proc.returncode == 0
    assert events[0]["reason"] == "could not parse hook input"


def test_ungoverned_tool_is_allowed_without_contacting_backend(run_hook):
    proc, events = run_hook({"tool_name": "Read", "tool_input": {"file_path": "/etc/x"}})
    assert proc.returncode == 0
    assert events == []


def test_auto_allow_exits_zero_and_logs_nothing(run_hook):
    stub = _Stub({"decision": "auto_allow"})
    try:
        proc, events = run_hook(_bash("ls"), url=stub.url)
    finally:
        stub.close()
    assert proc.returncode == 0 and events == []


def test_rejected_hold_blocks(run_hook):
    stub = _Stub({"decision": "hold", "hold_id": "h1", "review": {}},
                 {"status": "rejected", "decided_by": "owner"})
    try:
        proc, events = run_hook(_bash("git push origin master"), url=stub.url)
    finally:
        stub.close()
    assert proc.returncode == 2
    assert "BLOCKED: rejected by owner" in proc.stderr
    assert events == []


def test_approved_hold_allows(run_hook):
    stub = _Stub({"decision": "hold", "hold_id": "h1", "review": {}},
                 {"status": "approved", "decided_by": "owner"})
    try:
        proc, events = run_hook(_bash("git push origin master"), url=stub.url)
    finally:
        stub.close()
    assert proc.returncode == 0 and events == []


def test_undecided_hold_times_out_fails_open_and_is_logged(run_hook):
    stub = _Stub({"decision": "hold", "hold_id": "h9", "review": {}}, {"status": "pending"})
    try:
        proc, events = run_hook(_bash("gh pr merge 3"), url=stub.url, timeout_s="0.1")
    finally:
        stub.close()
    assert proc.returncode == 0
    assert events[0]["reason"] == "no decision within timeout"
    assert events[0]["hold_id"] == "h9"


def test_transient_poll_failures_do_not_end_the_hold(run_hook):
    # Live finding 2026-12-11: one poll that stalled past the request timeout
    # ended hold eaba8340 and let a push to master through undecided.
    stub = _Stub({"decision": "hold", "hold_id": "h2", "review": {}},
                 [None, None, {"status": "pending"}, None,
                  {"status": "rejected", "decided_by": "owner"}])
    try:
        proc, events = run_hook(_bash("git push origin master"), url=stub.url, timeout_s="20")
    finally:
        stub.close()
    assert proc.returncode == 2
    assert "BLOCKED: rejected by owner" in proc.stderr
    assert events == []


def test_poll_failures_past_the_grace_window_fail_open_and_are_logged(run_hook):
    stub = _Stub({"decision": "hold", "hold_id": "h3", "review": {}}, [None])
    try:
        proc, events = run_hook(_bash("git push origin master"), url=stub.url,
                                timeout_s="20", grace_s="1")
    finally:
        stub.close()
    assert proc.returncode == 0
    assert len(events) == 1
    assert events[0]["reason"].startswith("backend unreachable while polling")
    assert events[0]["hold_id"] == "h3"


def test_unexpected_decision_fails_open_and_is_logged(run_hook):
    stub = _Stub({"decision": "maybe"})
    try:
        proc, events = run_hook(_bash("sudo true"), url=stub.url)
    finally:
        stub.close()
    assert proc.returncode == 0
    assert events[0]["reason"] == "unexpected decision 'maybe'"


@pytest.mark.parametrize("tool,key", [
    ("Edit", "file_path"), ("Write", "file_path"),
    ("MultiEdit", "file_path"), ("NotebookEdit", "notebook_path"),
])
def test_file_tools_propose_the_resolved_real_path(run_hook, tmp_path, tool, key):
    real_dir = tmp_path / "backend" / "app" / "core"
    real_dir.mkdir(parents=True)
    link = tmp_path / "innocent"
    link.symlink_to(real_dir)
    stub = _Stub({"decision": "auto_allow"})
    try:
        proc, _ = run_hook(
            {"tool_name": tool, "tool_input": {key: "innocent/x.py"}, "cwd": str(tmp_path)},
            url=stub.url,
        )
    finally:
        stub.close()
    assert proc.returncode == 0
    body = stub.bodies[0]
    assert body["file_path"] == str(real_dir / "x.py")
    assert body["command"] == f"{tool} {real_dir / 'x.py'}"


def test_unwritable_log_still_fails_open(run_hook, tmp_path):
    run_hook.log.parent.mkdir(parents=True)
    run_hook.log.mkdir()  # a directory where the log file should be
    proc, _ = run_hook(_bash("git reset --hard"))
    assert proc.returncode == 0
    assert "could not write fail-open log" in proc.stderr


def test_fail_closed_hold_blocks_on_timeout(run_hook):
    stub = _Stub({"decision": "hold", "hold_id": "h7", "review": {}, "fail_closed": True},
                 {"status": "pending"})
    try:
        proc, events = run_hook(_bash("sudo cat /etc/x"), url=stub.url, timeout_s="0.1")
    finally:
        stub.close()
    assert proc.returncode == 2
    assert "BLOCKED: no decision within timeout on fail-closed hold h7" in proc.stderr
    assert events == []


class _PollFails(_Stub):
    """Answers /propose, then returns HTTP 500 for every poll."""

    def __init__(self, propose):
        super().__init__(propose)
        handler = self.server.RequestHandlerClass

        def do_GET(h):
            h.send_response(500)
            h.end_headers()

        handler.do_GET = do_GET


def test_fail_closed_hold_blocks_when_polling_fails(run_hook):
    stub = _PollFails({"decision": "hold", "hold_id": "h8", "review": {}, "fail_closed": True})
    try:
        proc, events = run_hook(_bash("sudo id"), url=stub.url)
    finally:
        stub.close()
    assert proc.returncode == 2
    assert "fail-closed hold h8" in proc.stderr
    assert events == []
