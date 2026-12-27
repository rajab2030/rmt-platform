#!/usr/bin/env bash
# Runs RMT on this computer to manage your applications. No Docker, no sudo.
# Made for Pop!_OS and Ubuntu. See tools/apps/README.md.
#
#   tools/apps/rmt-apps.sh          start RMT (stop it with Ctrl+C)
#   tools/apps/rmt-apps.sh key      show the access key
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
backend="$repo/projects/homelab-control-center/backend"
conf="${XDG_CONFIG_HOME:-$HOME/.config}/rmt"
data="${XDG_DATA_HOME:-$HOME/.local/share}/rmt"
port="${RMT_APPS_PORT:-18800}"
fail() { echo "Stopped: $*" >&2; exit 1; }

case "${1:-run}" in
  run) ;;
  key) [ -f "$conf/key" ] || fail "no key yet; start RMT once first"; cat "$conf/key"; exit 0 ;;
  *) fail "unknown command '$1' (use nothing, or: key)" ;;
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

# The environment is rebuilt only when the pinned package list changes.
venv="$data/venv"
if ! cmp -s "$backend/requirements.lock.txt" "$venv/installed.lock"; then
  echo "Preparing Python packages (first run only)..."
  "$python" -m venv --clear "$venv" || fail "could not create a Python environment; try: sudo apt install python3-venv"
  "$venv/bin/pip" install --quiet --disable-pip-version-check -r "$backend/requirements.lock.txt"
  cp "$backend/requirements.lock.txt" "$venv/installed.lock"
fi

export RMT_APPS_CONFIG="$conf/apps.toml"
export RMT_AUTH_ENABLED=true
RMT_OPERATOR_TOKENS="owner:$(cat "$conf/key")"
export RMT_OPERATOR_TOKENS
export RMT_EVIDENCE_DB="$data/governance_evidence.db"
export RMT_BUDGET_DB="$data/budget.db"
export RMT_RUNTIME_ENGINE=simulation   # the older container routes stay inert here
export RMT_VERIFY_OBSERVE_TIMEOUT_S="${RMT_VERIFY_OBSERVE_TIMEOUT_S:-30}"

echo "RMT: http://127.0.0.1:$port/apps/ui   (access key: $0 key)"
cd "$backend"
exec "$venv/bin/python" -m uvicorn app.main:app --host 127.0.0.1 --port "$port" --workers 1
