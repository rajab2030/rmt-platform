#!/usr/bin/env bash
# Runs RMT on this computer to manage your applications. No Docker, no sudo.
# Made for Pop!_OS and Ubuntu. See tools/apps/README.md.
#
#   tools/apps/rmt-apps.sh             start RMT here (stop it with Ctrl+C)
#   tools/apps/rmt-apps.sh install     run it in the background, also after a restart
#   tools/apps/rmt-apps.sh uninstall   stop that; settings and records stay
#   tools/apps/rmt-apps.sh key         show the access key
#
# After changing apps.toml or updating RMT, run install again.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
backend="$repo/projects/homelab-control-center/backend"
conf="${XDG_CONFIG_HOME:-$HOME/.config}/rmt"
data="${XDG_DATA_HOME:-$HOME/.local/share}/rmt"
port="${RMT_APPS_PORT:-18800}"
service="rmt-apps.service"
unit="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/$service"
page="http://127.0.0.1:$port/apps/ui"
fail() { echo "Stopped: $*" >&2; exit 1; }

case "${1:-run}" in
  run|install) ;;
  uninstall)
    systemctl --user disable --now "$service" 2>/dev/null || true
    rm -f "$unit"
    systemctl --user daemon-reload
    echo "RMT no longer runs in the background. Your applications keep running."
    exit 0 ;;
  key) [ -f "$conf/key" ] || fail "no key yet; start RMT once first"; cat "$conf/key"; exit 0 ;;
  *) fail "unknown command '$1' (use nothing, or: install, uninstall, key)" ;;
esac

[ "$(id -u)" -ne 0 ] || fail "run this as your own user, not with sudo"
systemctl --user show-environment >/dev/null 2>&1 \
  || fail "cannot reach your systemd user services; run this from a normal login session"

python=""
for candidate in python3.12 python3.13 python3; do
  if command -v "$candidate" >/dev/null && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 12))'; then
    python="$candidate"; break
  fi
done
[ -n "$python" ] || fail "Python 3.12 or newer is needed (this computer has $(python3 --version 2>&1))"

umask 077
mkdir -p "$conf" "$data"
if [ ! -f "$conf/apps.toml" ]; then
  cp "$backend/config/apps.example.toml" "$conf/apps.toml"
  echo "Created $conf/apps.toml (edit it to add applications)."
fi
[ -s "$conf/key" ] || "$python" -c 'import secrets; print(secrets.token_urlsafe(32))' > "$conf/key"

# The environment is rebuilt when the pinned package list changes, or when it
# no longer works: a system upgrade can replace the Python it was made with.
venv="$data/venv"
if ! cmp -s "$backend/requirements.lock.txt" "$venv/installed.lock" \
  || ! "$venv/bin/python" -c 'import fastapi, uvicorn' 2>/dev/null; then
  echo "Preparing Python packages (first run, or after an update)..."
  "$python" -m venv --clear "$venv" || fail "could not create a Python environment; try: sudo apt install python3-venv"
  "$venv/bin/pip" install --quiet --disable-pip-version-check -r "$backend/requirements.lock.txt"
  cp "$backend/requirements.lock.txt" "$venv/installed.lock"
fi

answers() {
  "$venv/bin/python" -c 'import sys, urllib.request as u; u.build_opener(u.ProxyHandler({})).open(sys.argv[1], timeout=2)' \
    "http://127.0.0.1:$port/health" 2>/dev/null
}

if [ "${1:-run}" = install ]; then
  ( cd "$backend" && RMT_APPS_CONFIG="$conf/apps.toml" "$venv/bin/python" -c '
import sys
from app.apps.config import AppsConfigError, load_apps
try:
    load_apps()
except AppsConfigError as exc:
    sys.exit(str(exc))
' ) || fail "fix $conf/apps.toml, then try again"
  systemctl --user stop "$service" 2>/dev/null || true
  if answers; then fail "RMT is already running in another window; press Ctrl+C there, then try again"; fi
  mkdir -p "$(dirname "$unit")"
  cat > "$unit" <<UNIT
[Unit]
Description=RMT, my applications
StartLimitIntervalSec=300
StartLimitBurst=5

[Service]
Environment=RMT_APPS_PORT=$port
ExecStart="$repo/tools/apps/rmt-apps.sh"
Restart=on-failure
RestartSec=5
SuccessExitStatus=143

[Install]
WantedBy=default.target
UNIT
  systemctl --user daemon-reload
  systemctl --user enable "$service"
  systemctl --user start "$service"
  ok=""
  for _ in $(seq 60); do if answers; then ok=1; break; fi; sleep 1; done
  [ -n "$ok" ] || fail "RMT did not start; see: journalctl --user -u $service -n 30"
  loginctl enable-linger 2>/dev/null \
    || echo "Note: RMT starts when you log in. To start it with the computer: sudo loginctl enable-linger $(id -un)"
  echo "RMT runs in the background: $page"
  exit 0
fi

export RMT_APPS_CONFIG="$conf/apps.toml"
export RMT_AUTH_ENABLED=true
RMT_OPERATOR_TOKENS="owner:$(cat "$conf/key")"
export RMT_OPERATOR_TOKENS
export RMT_EVIDENCE_DB="$data/governance_evidence.db"
export RMT_BUDGET_DB="$data/budget.db"
export RMT_RUNTIME_ENGINE=simulation   # the older container routes stay inert here
export RMT_VERIFY_OBSERVE_TIMEOUT_S="${RMT_VERIFY_OBSERVE_TIMEOUT_S:-30}"

echo "RMT: $page   (access key: $0 key)"
cd "$backend"
exec "$venv/bin/python" -m uvicorn app.main:app --host 127.0.0.1 --port "$port" --workers 1
