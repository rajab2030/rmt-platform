"""RMT-CAP-10 config -- env-overridable, read dynamically.

No ``app/core/**`` dependency. Defaults to disabled; the coding-agent
surface does nothing until ``RMT_CODING_AGENT_ENABLED`` is set.
"""
import os


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def enabled() -> bool:
    """Master switch for the ``/coding-agent/*`` routes. Default off
    (opt-in), same shape as ``RMT_HOMELAB_LOOP_ENABLED`` /
    ``RMT_AGENT_ENABLED`` / ``RMT_OPS_EVIDENCE_ENABLED``. Read dynamically so
    a drop-in edit + restart is enough to turn the surface on."""
    return _env_bool("RMT_CODING_AGENT_ENABLED", False)


def _agent_tokens_raw() -> str:
    """The raw ``name:token,...`` string, preferring a systemd
    ``LoadCredential=RMT_CODING_AGENT_TOKENS:<path>`` file (via
    ``$CREDENTIALS_DIRECTORY``) over the ``RMT_CODING_AGENT_TOKENS``
    environment variable -- same custody reasoning as the operator tokens
    (``app.ops.ops_config._operator_tokens_raw``)."""
    creds_dir = os.environ.get("CREDENTIALS_DIRECTORY", "").strip()
    if creds_dir:
        try:
            with open(os.path.join(creds_dir, "RMT_CODING_AGENT_TOKENS")) as f:
                return f.read()
        except OSError:
            pass
    return os.environ.get("RMT_CODING_AGENT_TOKENS", "") or ""


def agent_tokens() -> dict[str, str]:
    """Parse ``RMT_CODING_AGENT_TOKENS`` -> ``{token: agent_name}``.

    Same ``name:token,...`` format as ``RMT_OPERATOR_TOKENS``. An agent
    token is accepted ONLY by ``POST /coding-agent/propose`` and
    ``GET /coding-agent/holds/{hold_id}`` -- the two calls the hook makes. It
    is not an operator credential: every other route (``/decide``,
    ``/approve``, budget, loop, ...) still requires an operator token, so the
    governed agent cannot approve its own holds. Read dynamically so rotation
    is a drop-in edit + restart."""
    out: dict[str, str] = {}
    for entry in _agent_tokens_raw().split(","):
        entry = entry.strip()
        if not entry or ":" not in entry:
            continue
        name, _, token = entry.partition(":")
        name, token = name.strip(), token.strip()
        if name and token:
            out[token] = name
    return out


def agent_names() -> frozenset[str]:
    """Names configured in ``RMT_CODING_AGENT_TOKENS``. An operator token
    carrying one of these names is refused at ``/decide`` too, so a legacy
    operator token named after the agent cannot decide its own holds."""
    return frozenset(agent_tokens().values())
