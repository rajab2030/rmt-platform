"""Problems that do not stop an application today but will matter later.

Read-only: a warning never changes anything and never blocks an operation.
"""
import glob
import os
import time

from app.apps import runtime
from app.apps.config import AppSpec
from app.apps.runtime import AppState, Reason

# Nightly backups, with room for a computer that was off for a night.
BACKUP_MAX_AGE_S = 48 * 3600

# Unit file states that mean "nothing starts this by itself".
_NOT_STARTED_AT_BOOT = {"disabled", "linked", "linked-runtime", "masked", "masked-runtime"}


def _newest_backup(pattern: str) -> float | None:
    times = []
    for path in glob.glob(os.path.expanduser(pattern)):
        try:
            info = os.stat(path)
        except OSError:
            continue
        if info.st_size:
            times.append(info.st_mtime)
    return max(times, default=None)


def _backup_warning(spec: AppSpec) -> Reason | None:
    if spec.backup_unit:
        try:
            props = runtime.show(spec.backup_unit, "LoadState", "ActiveState")
        except runtime.RuntimeUnavailable:
            props = {}
        if props.get("LoadState") == "not-found":
            return Reason("backup_not_installed", spec.backup_unit)
        if props.get("ActiveState") == "failed":
            return Reason("backup_failed", spec.backup_unit)
    if spec.backup_files:
        newest = _newest_backup(spec.backup_files)
        if newest is None:
            return Reason("backup_none")
        if time.time() - newest > BACKUP_MAX_AGE_S:
            return Reason("backup_old", time.strftime("%Y-%m-%d", time.localtime(newest)))
    return None


def warnings_for(spec: AppSpec, observed: AppState) -> list[dict]:
    found = []
    if observed.unit_file_state in _NOT_STARTED_AT_BOOT:
        found.append(Reason("autostart_off", spec.unit))
    backup = _backup_warning(spec)
    if backup:
        found.append(backup)
    return [vars(warning) for warning in found]
