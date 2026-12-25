"""RMT-PROD P1 (S3) -- separation of duties for agent-originated approval holds.

Above-Core / operational. Config-gated by ``RMT_AUTH_SEPARATION`` (default
**off** -- opt-in, like every other P0/P1 toggle). No ``app/core/**`` change.

**S2-lite** made the granting / approving identity *recorded* (taken from the
authenticated operator, body values ignored). **S3** *enforces* the rule: for a
manual-approval hold that an **agent proposal** raised, the operator who
approves it (``POST /approve`` or ``POST /homelab/approve``) must not be the
operator who granted the agent's authority for it -- and must not be the
proposing agent id.

**Linking.** The Core hold carries no link back to the agent grant. So
``propose_and_govern`` records the provenance above-Core the moment it gets a
``manual_approval_required``::

    approval_id -> (grant_id, granted_by, agent_id, proposed_by, recorded_at)

and the two continuation routes call ``check_separation(approval_id, operator)``
before continuing.

**Scope.** Only agent-originated holds are gated (the S3 matrix line). A hold
with no provenance record -- e.g. the operator ``POST /execute`` -> hold flow --
is *not* an S3 concern and passes through.

**Who proposed.** ``proposed_by`` is the *authenticated* caller of the propose
route. ``agent_id`` may be free text, so it alone proves nothing.

**Lifetime.** Durable, in the shared evidence database: Core holds survive a
restart, so their provenance must too. Entries older than
``PROVENANCE_MAX_AGE_SECONDS`` are ignored and pruned opportunistically.

**Fail direction.** Recording provenance is fail-*open* (a bookkeeping failure
must not break a propose). The *check* is fail-*closed*: if it cannot decide --
including an agent-raised hold whose provenance is missing -- it denies the
continuation, and ``RMT_AUTH_SEPARATION=false`` is the escape hatch.
"""
import logging
import threading
import time

from pydantic import BaseModel

from app.core.intelligence.durable_store import EVIDENCE_DB_PATH, DurableStore
from app.ops import ops_config

logger = logging.getLogger("rmt.ops.separation")

# Generous -- well past the Core approval-hold TTL (300s). Provenance for a
# hold that can no longer be continued is just dropped.
PROVENANCE_MAX_AGE_SECONDS = 3600


# Prefix ``app.agent.adapter`` gives every agent-originated ``decision_id``.
AGENT_DECISION_PREFIX = "agent-"


class HoldProvenance(BaseModel):
    approval_id: str
    grant_id: str | None = None
    granted_by: str | None = None
    agent_id: str | None = None
    proposed_by: str | None = None
    recorded_at: float


class HoldProvenanceStorage(DurableStore):
    """New table in the shared evidence DB, same extension point as
    ``app.agent.authority.AuthorityGrantStorage``."""

    _table = "agent_hold_provenance"
    _key_field = "approval_id"

    def __init__(self, file_path=None):
        super().__init__(file_path=file_path, model=HoldProvenance)

    def prune(self, now: float) -> None:
        fresh = [r for r in self._records if not _stale(r, now)]
        if len(fresh) != len(self._records):
            self._replace_records(fresh)


_storage = HoldProvenanceStorage(file_path=EVIDENCE_DB_PATH)
_lock = threading.Lock()  # prune-then-save must not drop a concurrent save


def _stale(record: HoldProvenance, now: float) -> bool:
    return now - record.recorded_at > PROVENANCE_MAX_AGE_SECONDS


def reset() -> None:
    """Test hook. Clears the bound storage, durable rows included."""
    with _lock:
        _storage._replace_records([])


def record_hold_provenance(
    approval_id: str | None,
    *,
    grant_id: str | None,
    granted_by: str | None,
    agent_id: str | None,
    proposed_by: str | None = None,
) -> None:
    """Record who is behind an agent-raised manual-approval hold. Fail-open."""
    try:
        if not approval_id:
            return
        now = time.time()
        with _lock:
            _storage.prune(now)
            _storage.save(
                HoldProvenance(
                    approval_id=approval_id,
                    grant_id=grant_id,
                    granted_by=granted_by,
                    agent_id=agent_id,
                    proposed_by=proposed_by,
                    recorded_at=now,
                )
            )
        logger.debug(
            "S3: recorded hold provenance approval=%s granted_by=%s agent=%s "
            "proposed_by=%s",
            approval_id,
            granted_by,
            agent_id,
            proposed_by,
        )
    except Exception as exc:  # fail-open -- bookkeeping only
        logger.warning("S3 provenance recording skipped (non-fatal): %r", exc)


def get_hold_provenance(approval_id: str | None) -> HoldProvenance | None:
    if not approval_id:
        return None
    now = time.time()
    for record in reversed(_storage.get_all()):
        if record.approval_id == approval_id:
            return None if _stale(record, now) else record
    return None


def _is_agent_hold(approval_id: str | None) -> bool:
    """Whether the Core hold itself says an agent proposal raised it."""
    import app.core.intelligence.actions.approval_service as approval_service

    hold = approval_service.approval_hold_storage.get_by_id(approval_id)
    return hold is not None and hold.action.decision_id.startswith(
        AGENT_DECISION_PREFIX
    )


def separation_enabled() -> bool:
    return ops_config.separation_enabled()


def check_separation(approval_id: str | None, approver: str | None):
    """Return ``(ok: bool, reason: str)`` for continuing ``approval_id`` as
    ``approver``.

    ``ok`` values / reasons:
      * ``True,  "separation_disabled"``  -- toggle off (the default)
      * ``True,  "not_agent_originated"`` -- no provenance -> not an S3 concern
      * ``True,  "ok"``                   -- distinct identities
      * ``False, "approver_is_grantor"``  -- approver granted the authority
      * ``False, "approver_is_proposer"`` -- approver is the authenticated
        proposer, or equals the proposing agent id
      * ``False, "provenance_missing"``   -- an agent-raised hold with no record
      * ``False, "separation_check_error"`` -- fail-closed on an internal error
    """
    try:
        if not separation_enabled():
            return True, "separation_disabled"

        prov = get_hold_provenance(approval_id)
        if prov is None:
            if _is_agent_hold(approval_id):
                logger.warning(
                    "S3: blocked continuation of agent hold %s -- its "
                    "provenance record is missing",
                    approval_id,
                )
                return False, "provenance_missing"
            return True, "not_agent_originated"

        if approver and prov.granted_by and approver == prov.granted_by:
            logger.warning(
                "S3: blocked continuation of agent hold %s -- approver %r is "
                "the grantor of grant %s",
                approval_id,
                approver,
                prov.grant_id,
            )
            return False, "approver_is_grantor"

        if approver and approver in (prov.proposed_by, prov.agent_id):
            logger.warning(
                "S3: blocked continuation of agent hold %s -- approver %r is "
                "the proposer",
                approval_id,
                approver,
            )
            return False, "approver_is_proposer"

        return True, "ok"
    except Exception as exc:  # fail-closed -- this is a security gate
        logger.error(
            "S3 separation check failed for approval=%s (denying; set "
            "RMT_AUTH_SEPARATION=false to bypass): %r",
            approval_id,
            exc,
        )
        return False, "separation_check_error"
