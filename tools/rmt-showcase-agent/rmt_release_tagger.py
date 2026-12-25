#!/usr/bin/env python3
"""RMT release tagger -- create a Git release tag through RMT's governed path.

A small, standalone, stdlib-only client (same HTTP contract as
rmt_showcase.py and docs/operations/AGENT_API.md). It asks RMT to create ONE
tag in the repository RMT is configured with (RMT_AGENT_GIT_REPO_PATH on the
server -- this script only ever sends a tag name, never a path).

Flow:  grant (one op, one target, single use) -> preview (no side effects)
       -> propose -> [hold -> you approve or reject] -> execute -> verify.

Usage:
  RMT_TOKEN=<operator token> python3 rmt_release_tagger.py v1.2.0
  RMT_TOKEN=<operator token> python3 rmt_release_tagger.py v1.2.0 --dry-run

Options:
  --dry-run   Issue a grant and show RMT's predicted decision, then stop. The
              grant is left unused and expires on its own; nothing is created.
  --reason    Free-text reason recorded in the evidence (default: "release tag").

Environment:
  RMT_URL     RMT base URL (default http://127.0.0.1:8000)
  RMT_TOKEN   operator bearer token (required)
  RMT_TAGGER_AGENT_ID   agent id recorded in the evidence (default "release-tagger")

Exit codes: 0 = tag created AND verified; 1 = error; 2 = refused/rejected or
left held; 3 = executed but not verified as success; 4 = dry run only.

Honesty notes:
  * Approval needs a human at a terminal: you must type the tag name to approve
    (anything else rejects). If stdin is closed, the action is LEFT HELD, not
    approved. There is deliberately no auto-approve flag.
  * With one operator token you grant, propose and approve as the same person.
    Separate approvers need RMT_AUTH_SEPARATION and distinct tokens on the server.
  * "Executed" is not "verified": this script reports both and only exits 0 when
    RMT's own verification says verified_success.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

RMT_URL = os.environ.get("RMT_URL", "http://127.0.0.1:8000").rstrip("/")
RMT_TOKEN = os.environ.get("RMT_TOKEN")
AGENT_ID = os.environ.get("RMT_TAGGER_AGENT_ID", "release-tagger")

# Conservative: letters/digits/dot/dash/underscore, no leading dash or dot.
# Anything outside this is refused client-side, before RMT is even contacted.
_TAG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$")


def _fail(message: str, code: int = 1) -> None:
    print(f"error: {message}", file=sys.stderr)
    sys.exit(code)


def _call(method: str, path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"{RMT_URL}{path}", data=data, method=method)
    req.add_header("Authorization", f"Bearer {RMT_TOKEN}")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        _fail(f"{method} {path} -> HTTP {e.code}: {e.read().decode(errors='replace')}")
    except urllib.error.URLError as e:
        _fail(f"could not reach {RMT_URL} ({e.reason}) -- is RMT running?")


def _proposal(tag: str, grant_id: str, reason: str) -> dict:
    return {
        "agent_id": AGENT_ID,
        "goal": f"create release tag {tag}",
        "target": tag,
        "mechanism": "create",
        "reason": reason,
        "confidence": 90,
        "expected_state": "present",
        "grant_id": grant_id,
        "operational_context": "git",
    }


def _finish(decided: dict, tag: str) -> None:
    """Report executed vs verified separately; exit 0 only on verified_success."""
    executed = bool(decided.get("success"))
    verification = decided.get("docker_verification_status")  # RMT's field name
    print(f"  status:       {decided.get('status')}")
    print(f"  executed ok:  {executed}")
    print(f"  verification: {verification}")
    if executed and verification == "verified_success":
        print(f"\nOK: tag '{tag}' was created and RMT verified it.")
        sys.exit(0)
    if executed:
        print(f"\nWARNING: tag '{tag}' was executed but NOT verified as success "
              f"({verification}). Check the repository before relying on it.")
        sys.exit(3)
    print(f"\nFAILED: RMT did not create '{tag}'. message: {decided.get('message')}")
    sys.exit(2)


def main() -> None:
    ap = argparse.ArgumentParser(description="Create a release tag via RMT (governed).")
    ap.add_argument("tag", help="tag name, e.g. v1.2.0")
    ap.add_argument("--dry-run", action="store_true",
                    help="show RMT's predicted decision and stop (nothing is created)")
    ap.add_argument("--reason", default="release tag",
                    help="reason recorded in the evidence")
    args = ap.parse_args()

    if not RMT_TOKEN:
        _fail("RMT_TOKEN is required (an operator token from RMT_OPERATOR_TOKENS)")
    if not _TAG_RE.match(args.tag):
        _fail(f"invalid tag name {args.tag!r}: use letters, digits, '.', '-', '_' "
              f"(max 100, must start with a letter or digit)")

    print(f"RMT release tagger | {RMT_URL} | agent: {AGENT_ID} | tag: {args.tag}")

    grant = _call("POST", "/agent/authority/grant",
                  {"operation": "create", "target": args.tag,
                   "operational_context": "git"})
    print(f"\n1. Grant {grant['grant_id']}: create '{args.tag}' only, single use, "
          f"expires {grant['expires_at']}")

    body = _proposal(args.tag, grant["grant_id"], args.reason)
    preview = _call("POST", "/agent/act/preview", body)
    predicted = preview.get("predicted", {})
    print(f"2. Preview (no side effects): risk={predicted.get('risk_level')}, "
          f"approval={predicted.get('approval_mode')}")

    if args.dry_run:
        print("\nDry run: stopping here. The grant is unused and will expire.")
        sys.exit(4)

    outcome = _call("POST", "/agent/act", body)
    decision = outcome.get("decision")
    print(f"3. Proposal decision: {decision} ({outcome.get('detail')})")

    if decision == "allow":
        _finish({"status": "executed",
                 "success": outcome.get("execution_id") is not None,
                 "docker_verification_status": outcome.get("verification_status"),
                 "message": outcome.get("detail")}, args.tag)

    if decision not in ("hold", "escalated_hold"):
        print(f"\nREFUSED: RMT did not allow this ({decision}: {outcome.get('detail')}). "
              f"Nothing was created.")
        sys.exit(2)

    approval_id = outcome["approval_id"]
    print(f"\nHELD for approval (approval_id {approval_id}).")
    print(f"To approve, type the tag name exactly ({args.tag}). Anything else rejects.")
    try:
        typed = input("approve> ").strip()
    except EOFError:
        print("\nNo interactive input: the action is LEFT HELD (not approved). "
              "It expires on its own; nothing was created.")
        sys.exit(2)

    approved = typed == args.tag
    decided = _call("POST", f"/homelab/approve?approval_id={approval_id}"
                            f"&approved={'true' if approved else 'false'}")
    print(f"\n4. {'Approved' if approved else 'Rejected'} by operator:")
    if not approved:
        print(f"  status: {decided.get('status')}\n\nREJECTED: nothing was created.")
        sys.exit(2)
    _finish(decided, args.tag)


if __name__ == "__main__":
    main()
