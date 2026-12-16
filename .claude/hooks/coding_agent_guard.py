#!/usr/bin/env python3
"""RMT-CAP-10: Claude Code PreToolUse hook -- proposes a Bash command to the
RMT coding-agent governance surface before it runs.

Project-scoped: registered only in this repository's .claude/settings.json,
not a user-global config, so it governs Claude Code sessions in this repo
only.

Decision mechanism (the exit-code path only -- deliberately not the
richer/unverified stdout-JSON extras): exit 0 lets the command proceed,
exit 2 blocks it and Claude Code shows our stderr text as the reason.

Fail-open by design, not by accident (docs/RMT_CAP_10_PROPOSAL.md SS3d): if
the backend is unreachable, misconfigured, or a poll times out, the command
is allowed through with a warning on stderr. A governance layer that can
brick the tool it governs is worse than one that occasionally lets a command
through unreviewed while loudly saying so.

Configuration (env, all optional):
  RMT_CODING_AGENT_URL            -- base URL of the RMT backend
                                      (default http://127.0.0.1:8000)
  RMT_CODING_AGENT_TOKEN          -- bearer token (needed only if the
                                      backend has RMT_AUTH_ENABLED on). Use
                                      an RMT_CODING_AGENT_TOKENS *agent*
                                      token: it can propose and poll but
                                      can never decide a hold. An operator
                                      token also works but lets the agent
                                      approve its own holds.
  RMT_CODING_AGENT_POLL_TIMEOUT_S -- max seconds to wait for a human
                                      decision before failing open (default
                                      1800 -- 30 min). A live exercise found
                                      the original 120s default tuned for a
                                      human already at a terminal, not one
                                      reached by the notification this hold
                                      also fires (POST /coding-agent/propose
                                      -> notify_held): 120s left users failing
                                      open before they could even see the
                                      alert. If you raise this further, also
                                      raise the matching hook `timeout` (in
                                      seconds) in .claude/settings.json --
                                      Claude Code kills the hook process at
                                      that mark regardless of this value.
  RMT_CODING_AGENT_POLL_UNREACHABLE_S -- how long hold polls may keep
                                      failing in a row before the backend
                                      counts as gone (default 30). A single
                                      failed or stalled poll is retried, not
                                      treated as an outage: a live finding
                                      (2026-12-11) had one poll stall past
                                      the request timeout end a hold and let
                                      a push to master through undecided.
  RMT_CODING_AGENT_FAIL_OPEN_LOG  -- where fail-open events are appended as
                                      JSON lines (default
                                      $XDG_STATE_HOME/rmt/coding_agent_fail_open.jsonl,
                                      i.e. ~/.local/state/rmt/...). Local
                                      on purpose: the commonest fail-open is
                                      "backend unreachable", which a backend
                                      endpoint could never record.

Fail-closed holds: if the propose response says ``fail_closed`` (today: any
command matching the ``sudo`` rule), a hold that is not decided before the
poll timeout, or whose backend disappears while polling, BLOCKS instead of
failing open. A backend that is unreachable at propose time still fails open:
the hook cannot know the rule without it.

Governed tools: Bash (the command is proposed) and Edit / Write / MultiEdit
/ NotebookEdit (the real, symlink-resolved target path is proposed as
``file_path``; ``command`` carries a readable "<Tool> <path>" label).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE_URL = os.environ.get("RMT_CODING_AGENT_URL", "http://127.0.0.1:8000")
TOKEN = os.environ.get("RMT_CODING_AGENT_TOKEN")
POLL_TIMEOUT_S = float(os.environ.get("RMT_CODING_AGENT_POLL_TIMEOUT_S", "1800"))
POLL_UNREACHABLE_S = float(os.environ.get("RMT_CODING_AGENT_POLL_UNREACHABLE_S", "30"))
POLL_INTERVAL_S = 2.0
REQUEST_TIMEOUT_S = 5.0
FILE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
_LOGGED_TARGET_MAX = 500


def _fail_open_log_path() -> str:
    explicit = os.environ.get("RMT_CODING_AGENT_FAIL_OPEN_LOG")
    if explicit:
        return explicit
    state = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    return os.path.join(state, "rmt", "coding_agent_fail_open.jsonl")


def _record_fail_open(reason: str, context: dict) -> None:
    """Append one fail-open event. Never raises: a logging failure must not
    turn into a block (or a crash) of the tool being governed."""
    event = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "reason": reason,
        "tool": context.get("tool"),
        "target": (context.get("target") or "")[:_LOGGED_TARGET_MAX],
        "session_id": context.get("session_id"),
        "hold_id": context.get("hold_id"),
    }
    path = _fail_open_log_path()
    try:
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        with os.fdopen(fd, "a") as fh:
            fh.write(json.dumps(event) + "\n")
    except OSError:
        print("[coding-agent-guard] could not write fail-open log", file=sys.stderr)


def _fail_open(reason: str, context: dict) -> None:
    _record_fail_open(reason, context)
    _allow(f"{reason} -- failing open")


def _allow(message: str | None = None) -> None:
    if message:
        print(f"[coding-agent-guard] {message}", file=sys.stderr)
    sys.exit(0)


def _block(reason: str) -> None:
    print(f"[coding-agent-guard] BLOCKED: {reason}", file=sys.stderr)
    sys.exit(2)


def _request(method: str, path: str, body: dict | None = None) -> dict | None:
    """Return the parsed JSON response, or None on any failure (network,
    timeout, non-2xx, bad JSON) -- every failure mode here means "fail open",
    never "block"."""
    url = f"{BASE_URL.rstrip('/')}{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as resp:
            return json.loads(resp.read().decode())
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return None


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        _fail_open("could not parse hook input", {})
        return

    tool = payload.get("tool_name")
    tool_input = payload.get("tool_input") or {}
    cwd = payload.get("cwd") or os.getcwd()
    session_id = payload.get("session_id")

    if tool == "Bash":
        command = tool_input.get("command")
        if not command:
            _allow()
            return
        body = {"command": command, "cwd": cwd, "session_id": session_id}
        target = command
    elif tool in FILE_TOOLS:
        raw_path = tool_input.get("file_path") or tool_input.get("notebook_path")
        if not raw_path:
            _allow()
            return
        real_path = os.path.realpath(os.path.join(cwd, raw_path))
        target = f"{tool} {real_path}"
        body = {
            "command": target,
            "cwd": cwd,
            "session_id": session_id,
            "file_path": real_path,
        }
    else:
        _allow()
        return

    context = {"tool": tool, "target": target, "session_id": session_id}

    result = _request("POST", "/coding-agent/propose", body)
    if result is None:
        _fail_open("backend unreachable", context)
        return

    decision = result.get("decision")
    if decision == "auto_allow":
        _allow()
        return
    if decision != "hold":
        _fail_open(f"unexpected decision '{decision}'", context)
        return

    hold_id = result.get("hold_id")
    context["hold_id"] = hold_id
    review = result.get("review") or {}
    print(
        f"[coding-agent-guard] held for review: rule={review.get('risk_rule')} "
        f"risk={review.get('risk_level')} verdict={review.get('verdict')} "
        f"hold_id={hold_id} -- approve or reject via "
        f"POST {BASE_URL}/coding-agent/decide",
        file=sys.stderr,
    )

    fail_closed = result.get("fail_closed") is True

    deadline = time.monotonic() + POLL_TIMEOUT_S
    failing_since = None
    while time.monotonic() < deadline:
        hold = _request("GET", f"/coding-agent/holds/{hold_id}")
        if hold is None:
            now = time.monotonic()
            if failing_since is None:
                failing_since = now
            if now - failing_since < POLL_UNREACHABLE_S:
                time.sleep(POLL_INTERVAL_S)
                continue
            if fail_closed:
                _block(f"backend unreachable while polling fail-closed hold {hold_id}")
                return
            _fail_open("backend unreachable while polling", context)
            return
        failing_since = None
        status = hold.get("status")
        if status == "approved":
            _allow(f"approved by {hold.get('decided_by')}")
            return
        if status == "rejected":
            _block(f"rejected by {hold.get('decided_by')}")
            return
        time.sleep(POLL_INTERVAL_S)

    if fail_closed:
        _block(f"no decision within timeout on fail-closed hold {hold_id}")
        return
    _fail_open("no decision within timeout", context)


if __name__ == "__main__":
    main()
