#!/usr/bin/env python3
"""A small stand-in for ``systemctl --user`` that manages real processes.

State lives in $FAKE_SYSTEMD_DIR: ``<unit>.json`` holds {"cmd": [...]} and the
running pid. It lets the suite exercise real start/stop/crash behaviour on
hosts without systemd; ``test_real_systemd.py`` covers the real thing.
"""
import json
import os
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path

root = Path(os.environ["FAKE_SYSTEMD_DIR"])
args = [a for a in sys.argv[1:] if a not in {"--user", "--no-pager", "--"}]
verb, unit = args[0], args[-1]
file = root / f"{unit}.json"
(root / "calls.log").open("a").write(f"{verb} {unit}\n")


def alive(pid):
    if not pid:
        return False
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


if (root / "broken").exists():
    sys.exit("Failed to connect to bus")
if not file.exists():
    if verb == "show":
        print("LoadState=not-found\nActiveState=inactive\nSubState=dead")
        sys.exit(0)
    sys.exit(f"Unit {unit} not found.")

data = json.loads(file.read_text())


def stop():
    if alive(data.get("pid")):
        os.kill(data["pid"], signal.SIGKILL)
        while alive(data["pid"]):
            time.sleep(0.02)
    data["pid"] = None


def start():
    if not alive(data.get("pid")):
        data["pid"] = subprocess.Popen(
            data["cmd"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        ).pid
        data["inv"] = uuid.uuid4().hex


if verb == "show":
    pid = data.get("pid")
    active = "active" if alive(pid) else ("failed" if pid else "inactive")
    props = {"LoadState": "loaded", "ActiveState": active, "SubState": "x",
             "Result": "exit-code", "UnitFileState": "enabled", **data.get("props", {})}
    print("\n".join(f"{k}={v}" for k, v in props.items()))
    print(f"StateChangeTimestamp=\nInvocationID={data.get('inv', '')}")
    sys.exit(0)
if data.get("refuse"):
    sys.exit("Job failed. See logs for details.")
if verb in {"stop", "restart"} and not data.get("restart_is_noop"):
    stop()
if verb in {"start", "restart"}:
    start()
file.write_text(json.dumps(data))
