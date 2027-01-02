"""Which applications RMT may manage: an explicit, validated allow-list.

``RMT_APPS_CONFIG`` names a TOML file::

    [apps.parlez]
    name = "Parlez"
    unit = "parlez-trial.service"
    health_url = "http://127.0.0.1:3300/login"
    url = "http://127.0.0.1:3300/"        # optional: the "open" link
    backup_unit = "parlez-backup.service"                 # optional
    backup_files = "~/parlez-backups/parlez_live-*.dump"  # optional

Nothing outside this file can be started or stopped: the API accepts an
application id, never a unit name. An invalid file stops RMT from starting
rather than being partly applied.
"""
import os
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

_APP_ID = re.compile(r"[a-z][a-z0-9-]{0,39}")
_UNIT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.@-]{0,120}\.service")
_LOOPBACK = {"127.0.0.1", "localhost", "::1"}
_REQUIRED = {"name", "unit", "health_url"}
_ALLOWED = _REQUIRED | {"url", "backup_unit", "backup_files"}


class AppsConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class AppSpec:
    app_id: str
    name: str
    unit: str
    health_url: str
    url: str | None = None
    backup_unit: str | None = None
    backup_files: str | None = None


def _fail(message: str):
    raise AppsConfigError(f"RMT_APPS_CONFIG: {message}")


def _check_url(app_id: str, key: str, value: str, *, loopback: bool) -> None:
    try:
        parts = urlsplit(value)
        host, _ = parts.hostname, parts.port
    except ValueError:
        _fail(f"{app_id}.{key} is not a valid URL")
    if parts.scheme not in {"http", "https"} or not host or parts.username:
        _fail(f"{app_id}.{key} must be a plain http(s) URL")
    if loopback and (parts.scheme != "http" or host not in _LOOPBACK):
        _fail(f"{app_id}.{key} must be http on this machine (127.0.0.1)")


def parse_apps(data: dict) -> dict[str, AppSpec]:
    if set(data) - {"apps"}:
        _fail(f"unknown top-level keys: {sorted(set(data) - {'apps'})}")
    entries = data.get("apps")
    if not isinstance(entries, dict) or not entries:
        _fail("no [apps.<id>] entries")

    specs: dict[str, AppSpec] = {}
    units: set[str] = set()
    for app_id, entry in entries.items():
        if not _APP_ID.fullmatch(app_id):
            _fail(f"invalid application id {app_id!r}")
        if not isinstance(entry, dict):
            _fail(f"{app_id} must be a table")
        if set(entry) - _ALLOWED:
            _fail(f"{app_id} has unknown keys: {sorted(set(entry) - _ALLOWED)}")
        if _REQUIRED - set(entry):
            _fail(f"{app_id} is missing: {sorted(_REQUIRED - set(entry))}")
        for key, value in entry.items():
            if not isinstance(value, str) or not value.strip():
                _fail(f"{app_id}.{key} must be non-empty text")
        unit = entry["unit"]
        if not _UNIT.fullmatch(unit):
            _fail(f"{app_id}.unit must be a plain <name>.service unit name")
        if unit.startswith("rmt-"):
            _fail(f"{app_id}.unit: RMT does not manage its own services")
        if unit in units:
            _fail(f"unit {unit} is listed twice")
        units.add(unit)
        _check_url(app_id, "health_url", entry["health_url"], loopback=True)
        if "url" in entry:
            _check_url(app_id, "url", entry["url"], loopback=False)
        if "backup_unit" in entry and not _UNIT.fullmatch(entry["backup_unit"]):
            _fail(f"{app_id}.backup_unit must be a plain <name>.service unit name")
        if "backup_files" in entry and not entry["backup_files"].startswith(("/", "~/")):
            _fail(f"{app_id}.backup_files must start with / or ~/")
        specs[app_id] = AppSpec(app_id=app_id, **entry)
    return specs


def load_apps() -> dict[str, AppSpec]:
    """The configured applications; empty when the feature is off."""
    raw = os.environ.get("RMT_APPS_CONFIG", "").strip()
    if not raw:
        return {}
    try:
        data = tomllib.loads(Path(raw).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        _fail(f"cannot read {raw}: {exc}")
    return parse_apps(data)
