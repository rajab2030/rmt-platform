# RMT — Project Context (Stable Project Brain)

> **Purpose:** This is the stable bootstrap/context document for the RMT project.
> A new technical session reads this FIRST, then `HANDOFF.md` (fine-grained
> session history), then the governing documents, and verifies consequential
> claims against the repository.
>
> `RMT_CONTEXT.md` = stable project brain / bootstrap context.
> `HANDOFF.md` = fine-grained session history / continuation context.

---

## Session checkpoint — 2026-09-14 (read before older next-action text)

**Update 2026-09-15:** the owner approved the compatibility direction and
authorized preparation of the narrowly scoped implementation contract. The draft
is saved at
[`docs/RMT_BUDGET_CONTROL_COMPATIBILITY_IMPLEMENTATION_CONTRACT.md`](docs/RMT_BUDGET_CONTROL_COMPATIBILITY_IMPLEMENTATION_CONTRACT.md).
A subsequent conflict audit found that its proposed `app/core/**` changes violated
the then-standing no-further-freeze-deviation directive and zero-Core-edit domain
rule, so work stopped before implementation. The governance decision below later
superseded that absolute rule through a controlled exception; this historical
conflict finding remains evidence of why the explicit amendment was required.

**Governance decision update, 2026-09-15:** after establishing restore point
`9ff3406` / tag `rmt-pre-domain-assessment-core-amendment`, the owner explicitly
approved superseding the absolute no-deviation directive with a controlled
exceptional-change procedure. The governance documents now admit the generic
domain-assessment and exact instruction/adapter-binding contract to implementation
review. This is not production-code implementation authorization. No Core code,
deployment, commit, or push is authorized by that decision.

**Implementation update, 2026-09-15:** the owner subsequently approved the
updated contract for production-code implementation. The bounded compatibility
slice is implemented, validated, accepted, and re-frozen in the worktree at the
approved contract boundary. The full backend collection passes: **574 passed, 3
skipped (577 collected)**. The separately authorized harness correction is
test-only (`conftest.py` uses `httpx2.AsyncClient` + `ASGITransport` and bypasses
the environment-blocked AnyIO portal); no dependency, startup, authentication, or
production behavior was changed. No deployment, restart, commit, or push was
performed. See the contract §11 and latest HANDOFF entry.

**Final Core closure, 2026-09-15:** the owner closed the temporary exception
procedure after accepting this amendment. No future Core amendment, freeze
deviation, Core milestone, or C08 is admissible. Every future domain—including
Budget Control—must use the frozen contracts unchanged and remain above Core; an
incompatible scenario is deferred or rejected rather than used to reopen Core.
Per `docs/MCR_SUPERVISORY_CONTRACT.md` §33, a capability or domain that cannot
comply with RMT's policies, rules, architecture, and governed lifecycle does not
belong to RMT.

**Historical Budget Control planning update, 2026-09-15:** the owner approved the above-Core
implementation contract, then directed that implementation be left to the next
session. The approved contract defines the domain ledger, transaction/concurrency
boundary, durable approval workflow, permissions, trusted governed integration,
independent verification, recovery, APIs/UI, negative tests, and Definition of
Done. This checkpoint is superseded by the 2026-09-16 implementation update below.

**Budget Control implementation update, 2026-09-16:** the approved above-Core
slice is implemented under `backend/app/budget/**` with minimal `app/main.py`
wiring and four frontend views. The complete backend gate passes **593 passed, 3
skipped (596 collected)**; Budget-focused tests are **19 passed**; Python compile,
focused Ruff, frontend build/Oxlint, isolated Chromium/Playwright acceptance, and
`git diff --check` pass. No `backend/app/core/**` file changed. The Definition of
Done evidence is complete. Release `df0e039` was pushed to `origin/master`; the
backend was deployed through the documented systemd path and verified healthy over
loopback and TLS. Budget schema v1 is initialized but unbootstrapped, with no
organization, budget, or financial mutation. Frontend deployment commit `4bb73a2`
defines the immutable static-release/Caddy path and same-origin HTTPS API routing;
release `4bb73a2eb7c1` is live and verified with curl and Chromium.

The owner selected **RMT Budget Control** for product/compatibility proposal
development. Drafts are saved in
[`docs/RMT_BUDGET_CONTROL_PROPOSAL.md`](docs/RMT_BUDGET_CONTROL_PROPOSAL.md) and
[`docs/RMT_BUDGET_CONTROL_CORE_COMPATIBILITY_PROPOSAL.md`](docs/RMT_BUDGET_CONTROL_CORE_COMPATIBILITY_PROPOSAL.md).
The product direction and implementation contract are approved. The generic
compatibility implementation is accepted; the Budget product implementation and
Definition of Done evidence are complete, and its backend and frontend are deployed.

Static review at HEAD `834ca3d` found that the governed action path uses fixed
policy/simulation: `create` is assessed as container creation, medium risk,
rollback available. A proposed generic registered domain policy/risk extension
would keep budget concepts above Core; the required governance decision is now
recorded above. The later Budget implementation supplies the transactional ledger,
long-lived requests, domain roles, governed routes, and financial recovery above
Core.

**Resume:** read the implementation contract §16, operations guide, and latest
HANDOFF.md note and recheck repository state. The generic exception is accepted
and re-frozen at its contract boundary, and the exception procedure is permanently
closed. Budget's backend and frontend are deployed, but its production database is
intentionally unbootstrapped. Do not modify Core or perform bootstrap/business
mutations without separate authority.
User intent is a real business application built on RMT, not further Docker or
Uptime Kuma work.
(2026-09-28 owner decision: a test-only local evaluation harness —
`docker-compose.yml` + `demo/` — is permitted. It packages RMT for trial only;
RMT runs the `simulation` engine inside it with no Docker socket, Docker stays a
replaceable adapter, and systemd + Caddy remain the only deployment path. See
`demo/README.md` and HANDOFF.md.) No new Core milestone is assigned.

The current complete backend gate is **593 passed, 3 skipped** and isolated browser
acceptance passes. Production deployment is verified as described above. Older status
text below is historical where it conflicts with this checkpoint; authority
documents still govern architecture. See HANDOFF.md for additional evidence limits.

## 1. RMT identity and purpose

**RMT is a platform for running and managing different applications from one
place, whatever they run on** (owner decision 2026-12-27, restoring the
founding v0.2 architecture; `docs/RMT_MASTER_DEFINITION.md` is authoritative).
Docker is one runtime, not the basis; governance serves the applications.
RMT stands for **Run, Monitor, Track** (owner decision 2026-12-28).
"Risk-Mitigated Transactions" (2026-09-11) is no longer the definition.

**Next action (2026-12-27):** prove the application runtime
(`backend/app/apps/`, `tools/apps/`) by running Parlez on the owner's
Pop!_OS computer without Docker. No new agent-governance capability until then.

RMT is a general-purpose intelligent control, execution, and governance
platform. The Core is domain-agnostic: it governs services, applications,
systems, and AI agents without embedding the rules of any particular domain.

The Core is a **finite** capability set. It is not an indefinitely expanding
architecture.

## 2. Core lifecycle

**Understand → Decide → Govern → Authorize → Execute → Verify → Learn**

The single authoritative governed mutation path is:

`execute_governed_action` → `execution_engine.execute` → adapter

## 3. Core/domain boundary

- **Core:** generic platform capability (observation, intelligence, decision,
  governance, risk, approval, authorization, controlled execution, adapter
  boundary, verification, audit/trace, learning/history, self-management,
  controlled evolution, platform validation).
- **Above-Core / domain:** Banking Risk Management, Budget Control, AI Agent
  Governance, IT/Cloud Operations, concrete Docker/provider adapters, products,
  integrations, applications, UI.
- A useful capability is **not** automatically a Core requirement.

## 4. Finite Core Target-State principle

The Target State is a **completion boundary**, not an implementation plan.
The Core is complete when one governed lifecycle is real, connected, enforced,
observable, verifiable, and evidenced. A class/module/isolated test is not
completion evidence by itself.

## 5. Governing documents and their authority

| Document | Role |
|---|---|
| `docs/RMT_MASTER_DEFINITION.md` | Top authority — defines RMT and Core/domain boundary |
| `docs/RMT_CORE_TARGET_STATE.md` | Top authority — finite Core Target State and completion criteria |
| `docs/RMT_CORE_GAP_MATRIX.md` | Verified gaps vs Target State (status record) |
| `docs/RMT_CORE_REMAINING_ROADMAP.md` | Finite implementation roadmap and milestone status |
| `AGENTS.md` | Agent operating contract (authority hierarchy, rules) |
| `RMT_CONTEXT.md` / `HANDOFF.md` | Coordination/continuation (not architecture authority) |

Governing documents take precedence over assumptions. Repository evidence takes
precedence over conversation memory.

**External-facing explainers** (derived from the above; not architecture
authority): `docs/RMT_GUARANTEES.md` (what each lifecycle stage does and does
not assert), `docs/RMT_THREAT_MODEL.md` (assets, trust boundary, adversary,
residual risks), `docs/RMT_FROZEN_CORE_DEBT.md` (recorded frozen-Core gaps +
triggers), `docs/RMT_IMPROVEMENT_ROADMAP.md` (prioritized above-Core
improvements).

## 6. Major established architectural decisions

- **Single governed mutation boundary:** `execute_governed_action` is the only
  Core-scope production mutation path; no equivalent unmanaged path remains.
- **Policy relationship:** action policy is the authoritative governance gate;
  execution policy is a deny-only final safety check.
- **Risk relationship:** governance risk is authoritative for approval;
  execution risk is a final independent assessment, consistent and traceable.
- **Durable evidence:** authorization, approval/hold, approval-record, audit,
  trace, and verification are durable via `DurableStore` (SQLite-backed since
  T0-1, 2026-09-09 — `data/governance_evidence.db`, one table each; interface
  unchanged; was six JSON files), correlated by stable identifiers.
- **Verification authority:** post-execution verification uses a trusted
  internal observer resolved from the execution request; it is never
  caller-controlled (B3/B4). Adapter success alone cannot manufacture
  `verified_success`.
- **Evolution & self-management:** validated through the governed service
  boundary (`execute_governed_change`, `execute_self_management_decision`).
  No HTTP evolution route is required.
- **Adapters are executors only:** they do not authorize, approve, override
  policy, redefine risk, or manufacture governance evidence.

## 7. Architectural boundaries and anti-bypass principles

- No second mutation boundary.
- No direct execution without a valid, bound authorization.
- Authorization is created at a single site inside the governed chain.
- Approval continuation stays within the governed path.
- Adapter selection/redirection is constrained (e.g., evolution is bound to the
  `module_change` adapter).
- Learning/history is read-only and cannot invoke execution, mint
  authorization, or mutate governance state.
- Blocked/denied/unknown paths never reach an adapter.

## 8. Completed milestones and status

| Milestone | Capability | Status |
|---|---|---|
| RMT-C01 | Governed Execution Boundary | CLOSED |
| RMT-C02 | Durable Governance Evidence | CLOSED |
| RMT-C03 | Post-Execution Verification | CLOSED |
| RMT-C04 | Generalized Understand → Decide Completion | CLOSED |
| RMT-C05 | Controlled Platform Self-Management | CLOSED |
| RMT-C06 | Controlled Platform Evolution | CLOSED |
| RMT-C07 | Platform Validation and Freeze | CLOSED — Platform Freeze |

Closed milestones must not be reopened without evidence.

## 9. Current milestone / status

**C01–C07: CLOSED.** **RMT Core Target State: ACHIEVED.** **RMT Core Platform
Freeze: REACHED** (freeze commit `46a4441` — "RMT Core Platform Freeze"). Core
validation: **122 tests passed**; no reachable production-equivalent governance
bypass; no remaining required Core capability. There is intentionally **no C08**.
The RMT Core is now considered frozen.

**The repository is now PUBLIC (2026-09-12):**
[`github.com/rajab2030/rmt-platform`](https://github.com/rajab2030/rmt-platform).
Owner directive, after (a) an explicit git-history secret audit (clean — only
fixture test tokens and one benign private-LAN URL, no real credentials ever
committed) and (b) a real, independently-corroborated live exercise of the
Agent Governance Gateway against the production service (T0-6, see §12 below
and `docs/RMT_CAPABILITIES_EVIDENCE.md` §"T0-6"). **Only the source
repository and docs are public — the running service itself is unaffected:**
still bound to `127.0.0.1:8000` behind the LAN-only Caddy reverse proxy
(S4), operator-token-gated, not internet-reachable. Going public raises the
bar on everything committed from here on — no exceptions, no "it's just a
local homelab" framing anymore; assume every commit is read by a stranger.

## 10. Current verified implementation state

- Full intelligence testing suite: **122 passed** (verified).
- C07 HTTP validation artifact exists:
  `app/core/intelligence/testing/test_http_entrypoints.py` (7 tests).
- D1 production correction applied (`app/core/intelligence/service.py`:
  `calculate_platform_health` reads `observation.signals.get("cpu_usage", 0)` /
  `.get("memory_usage", 0)`), with a focused regression test
  (`test_deviation_branch_uses_signals_contract`).
- `GET /intelligence/health` returns HTTP 200.
- G2 Core-boundary review: **PASS** (no genuine Core implementation gap after D1).
- Durable evidence stores are clean under the committed HTTP artifact.

## 11. Current remaining work

- No remaining Core work. The finite Core Target State is validated and the RMT
  Core is frozen.
- The next phase is **not Core development** and must not reopen C01–C07.
- No future Core amendment is admissible. An incompatible capability remains
  outside RMT, is deferred, or is rejected.

## 12. Current immediate next action

**Above-Core capabilities (completed):**
- **RMT-CAP-01 — Homelab Operations (Learn closure):** COMPLETED & VERIFIED.
  Closed the missing Learn stage in the Homelab operational loop; full lifecycle
  `Understand → Decide → Govern → Authorize → Execute → Verify → Learn`.
- **RMT-CAP-02 — Engineering Change-Impact & Risk Analysis:** COMPLETED &
  VERIFIED. Read-only, deterministic, evidence-backed engineering analysis
  (component resolution, impact, engineering-change risk, recommendation).
  See `docs/RMT_CAPABILITIES_EVIDENCE.md`.
- **RMT-CAP-03 — Homelab Remediation Approval-Continuation Learn Closure:**
  COMPLETED & VERIFIED. The executed outcome of an approval-continuation
  remediation is now recorded as a learning record with above-Core Docker
  verification (`app/homelab/continuation.py`, `POST /homelab/approve`).
- **RMT-CAP-04 — Continuous Homelab Operational Loop:** COMPLETED & VERIFIED
  (2026-09-07). Runs the existing single-shot Homelab governed lifecycle on a
  cadence under supervision — cadence + guardrails only, no new mutation path.
  `app/homelab/operational_loop.py` + `loop_config.py`; routes
  `GET/POST /homelab/loop/{status,start,stop,clear}`. Ships disabled;
  **ENABLED on the live server 2026-09-07** via systemd drop-in
  `rmt-control-center.service.d/cap04-loop.conf`
  (`RMT_HOMELAB_LOOP_ENABLED=true`). Guardrails: approval retained (holds never
  auto-continued), flap-guard/quarantine, cooldown, duplicate-hold guard
  (read-only hold + record store query → `awaiting_approval`; a hold blocks only
  while still-actionable — not terminally recorded, not past its TTL),
  single-flight, fail-safe. Diff confined to `app/homelab/**` + `app/main.py`;
  no `app/core/**` change. Validation: 17 focused + 38 Homelab + 122 Core + 177
  full, all passed. **Live-demonstrated on the real homelab 2026-09-07**
  (owner-authorized; isolated instance; fault-inject → held → approve → governed
  restart → Docker `verified_success` → loop stood down; PASS). See
  `docs/RMT_CAP_04_PROPOSAL.md`, `docs/RMT_CAPABILITIES_EVIDENCE.md`, and the
  `HANDOFF.md` session notes.

**MCR/T13 disposition — RECORDED 2026-09-07** (`docs/RMT_T13_DISPOSITION.md`):
ACCEPT (with constraint) + BOUND + DEFER. T13 is a policy-completeness gap in the
MCR-EXP-3 simulation, not a live defect in RMT Core or CAP-01..04. CAP-04 may be
*enabled* only inside its safe-enablement envelope (every `REMEDIATION_POLICY`
entry independent + `requires_approval=True`; guard test
`test_remediation_policy_within_cap04_safe_envelope`). The full
dependency-cascade escalation fix is delivered by **CAP-05 (5A)** and the
disposition is **CLOSED** (2026-09-07): `app/agent/dependency_guard.py` is live,
wired to the above-Core homelab dependency map `app/homelab/dependencies.py`
(recorded all-independent) unioned with the Core context. No edges today → no
escalation; adding any edge escalates the matching allowed op automatically.

- **RMT-CAP-05 (5A) — Governed Agent Surface:** COMPLETED & VERIFIED
  (2026-09-07). MCR child-contract surface (`app/agent/`): an agent *proposes* a
  consequential homelab op → `AgentProposal` → `execute_governed_action` (same
  single boundary). Single-use, time-limited, scoped authority grants
  (capability ≠ authority); T13 dependency-cascade escalation; deterministic
  reference agent; routes `POST /agent/{authority/grant,act}` + read-only
  `GET /agent/{status,authority}`. Ships disabled (`RMT_AGENT_ENABLED`);
  **ENABLED on the live server 2026-09-07** (see the 5B bullet + §Next action).
  Diff confined to `app/agent/**` + `app/main.py`; no `app/core/**` change; no
  new mutation path; held proposals never auto-continued. 20 focused + 122 Core
  (unchanged) + 197 full, all passed.
- **RMT-CAP-05 (5B) — LLM-Backed Agent Adapter:** COMPLETED & VERIFIED
  (2026-09-07). A local LLM (`deepseek-v4-flash:cloud` via Ollama) turns a
  natural-language goal into a structured `AgentProposal` that runs the
  identical 5A path (authority → T13 → governance → human approval). The LLM
  only proposes — no execution/tools/authority/continuation. Fail-closed parse
  + allow-list validation; `POST /agent/act/llm`; disabled by default
  (`RMT_AGENT_LLM_ENABLED`). Diff confined to `app/agent/**`; no `app/core/**`
  change; no autonomous loop. 17 focused + 37 agent + 122 Core (unchanged) +
  214 full, all passed. See `docs/RMT_CAP_05B_PROPOSAL.md`.
  **5A + 5B ENABLED on the live server 2026-09-07** — systemd drop-in
  `rmt-control-center.service.d/cap05-agent.conf`
  (`RMT_AGENT_ENABLED=true` + `RMT_AGENT_LLM_ENABLED=true`); `GET /agent/status`
  → `enabled: true`, `llm.enabled: true`, `active_grants: 0`. The surface is
  request-driven only (no background task) — inert until an operator both issues
  a grant and approves the resulting hold; every proposal is human-approval
  gated; T13 active but a no-op (no dependency edges). **Controlled LLM exercise
  on live :8000 (target `dozzle`) — PASS**: no-grant → `no_authority`;
  do-nothing goal → `no_proposal`; fault-inject → grant → LLM proposes → held →
  approve → governed `docker` start (exec `37ab18bf…`, authorization
  `decision_id agent-llm-agent-…`); replay → `grant_consumed`; scope mismatch
  held. One **finding** recorded (not a defect): `continue_remediation`
  (`/homelab/approve`) runs the above-Core Docker verify + executed-Learn
  closure only for `REMEDIATION_POLICY` components (`uptime-kuma` only), so the
  `dozzle` run got the held-state Learn record but not `verified_success`. See
  `docs/RMT_CAPABILITIES_EVIDENCE.md` §CAP-05 + the `HANDOFF.md` session note.

**Next action:** the next above-Core capability is to be selected by the owner
from the candidate directions. **Full menu: `docs/RMT_ABOVE_CORE_ROADMAP.md`**
(2026-09-07) — the fit profile (what RMT governs effectively), plus Tier 0
operational-readiness completion, Tier 1 homelab depth, Tier 2 new domains on
the frozen Core (AI Agent Governance Gateway, Cloud/IaC Ops, Kubernetes Ops,
Financial/Approval Control, Data & ML Ops), Tier 3 platform surface, and the
lone Core-change candidate (E3), each scoped Objective/Boundary/DoD. Nothing
there is authorized until the owner selects it and an approved per-capability
proposal exists. A **production-readiness gap matrix** exists
(`docs/RMT_PRODUCTION_READINESS.md`, 2026-09-07): above-Core / operational, does
not reopen C01–C07. Threat model set to **(b) trusted LAN, few operators**.
**P0 batch implemented + DEPLOYED 2026-09-07** (`docs/RMT_PROD_P0_PROPOSAL.md`,
APPROVED; commit `c4f63a3`): **S1** operator auth + **S2-lite** identity (new
`app/ops/`, `require_operator` on all mutating routes + `/agent/*`;
`RMT_OPERATOR_TOKENS`; authenticated name now lands in the evidence), **E1**
atomic evidence writes (owner-authorized frozen-Core hardening of
`durable_store._persist`), **O2** held-action webhook alerting (log sink).
**D1** deps pinned + lock; **D2/D5** `docs/operations/DEPLOY.md` + `CONFIG.md`.
Validation: **254 tests pass** (214 + 40); Core intelligence 126 (122 unchanged
+ 4). **Live on :8000 since 12:36 UTC** — `auth.conf` (tokens `ragb`/`ops2`,
`sudo cat` to read) + `bind-loopback.conf` deployed; verified: unauth → 401,
authed → 200, `granted_by` = operator, app on `127.0.0.1:8000` only, evidence
intact, CAP-04 loop + agent still healthy. **E2 CLOSED 2026-09-07** — owner
chose **above-Core reconciliation** over a Core fix: new `app/ops/reconcile.py`
(`reconcile_holds_against_records`), called in the `app/main.py` startup
lifespan, corrects any `pending` hold whose approval **record** is terminal
against the authoritative record store and re-persists atomically; fail-open,
never invents a resolution, no `app/core/**` change. Full suite **263 passed**
(254 + 9 `test_reconcile.py`). Committed 2026-09-08 (`b485365`). **E2 is live** — the
2026-09-08 host reboot auto-started the service from the working tree; the
startup reconcile ran and corrected the two stale holds (`316257fc` →
`approved`, `79d6383a` → `rejected`), leaving the genuinely-unresolved
`54f685f6` (`manual_required` record) untouched; re-run now is a no-op.
**S4 CLOSED 2026-09-08** — Caddy `2.6.2` TLS reverse proxy installed + enabled;
`/etc/caddy/Caddyfile` from `deploy/Caddyfile`, `tls internal` CA trusted on the
host. Verified on `<lan-ip>`: `https://` → 200 CA-validated, `http://` →
308 redirect, no-token `POST` → 401, open GET → 200, app refuses `:8000`
off-loopback, CAP-04 loop healthy through the proxy. Remaining: import the Caddy
root CA on other operator machines.
**P0 IS FULLY CLOSED (2026-09-08)** — S1, S2-lite, E1, E2, O2, S4 all live and
verified. **E6 + R1 also closed 2026-09-08:** `reconcile.py` extended to
`reconcile_governance_stores` (E2 hold correction **+** `audit_authorizations`,
a read-only startup integrity audit of the execution-authorization store against
holds/records — logs `missing_record` / `contradicts_rejection` /
`record_not_terminal` / `hold_still_pending`, never writes; the authz store is
Core-owned append-only so read-only by design). `test_reconcile.py` now 18 tests
(9 E2 + 9 E6). Hard-kill restart test PASSED — all six evidence stores
byte-identical on reload. E1/E2/E6 all closed → restart provably faithful.
**E3 also closed 2026-09-08** (above-Core, no Core change): new
`app/ops/execution_evidence.py::record_failed_execution_evidence` — when the
adapter was invoked and returned `success=False` (which produced no verification
record — callers gate `verify_*` on `result.success`), writes one
`VerificationResult` to the existing store with a distinct status
`adapter_execution_failed`, correlated by `execution_id`; bounded
(blocked-before-adapter outcomes untouched), idempotent, fail-open. Wired at
`/execute`, `/approve`, `/homelab/remediate`, `/homelab/approve` and the agent
adapter's failure branch. `test_execution_evidence.py` 19 tests + 1 agent
end-to-end. All five `AGENTS.md` §11 outcomes now distinguishable in evidence.
**S3 also closed 2026-09-08** (above-Core, config-gated by `RMT_AUTH_SEPARATION`,
default off): new `app/ops/separation.py` — `propose_and_govern` records
`approval_id → {grant_id, granted_by, agent_id}` on a hold; `/approve` +
`/homelab/approve` call `check_separation()` first and return **403** if the
approver granted the agent's authority (`approver_is_grantor`) or is the
proposing agent (`approver_is_proposer`); non-agent holds pass through; the
check fails **closed**. `GET /agent/status` exposes `separation_of_duties`.
`test_separation.py` 14 tests. Also fixed a pre-existing `test_auth.py`
isolation gap that was polluting the Core evidence stores; 22 stray `target: x`
records cleaned from traces/audit/verifications via
`scripts/clean_test_pollution.py`.
**E4 + E5 also closed 2026-09-08:** E4 = `app/ops/retention.py::archive_aged_evidence`
runs on startup (after the reconcile) — evidence older than
`RMT_EVIDENCE_RETENTION_DAYS` (default 90; `<=0` disables) moves to an
append-only `<name>.archive.jsonl` beside the store; bounded, idempotent,
fail-open; `test_retention.py` 10 tests. E5 = `backend/scripts/rmt-evidence-{backup,restore}.sh`
+ `rmt_evidence_verify.py` (stdlib-only structural + cross-store integrity check)
+ `docs/operations/RMT_EVIDENCE_RECOVERY.md`; backup is `VACUUM INTO` hot-safe +
`sha256`, restore refuses while the service is up. **Full app suite 316 passed**
(306 + 10). D4 proposal revised to rev-2 (`7dab721`) — S3/E3 recorded done,
`ActionType` blocker + dual-approval scoped, sequencing = hold D4 until E4/E5
close (now done). **O3 also closed 2026-09-08:** `notify_ops` (same webhook
sink as O2) alerts on CAP-04 loop quarantine + cycle error; new unauthenticated
`GET /health` (`ok`/`degraded`) + `backend/scripts/rmt-heartbeat.sh` (cron
inverted dead-man's switch) cover service-down. `test_health.py` +
`test_notifications.py`/`test_operational_loop.py` extensions. **V2 also closed
2026-09-08:** `backend/scripts/ci.sh` (throwaway venv from `requirements.lock.txt`
+ errors-only `ruff` [`backend/ruff.toml`, `app/core` excluded] + full suite,
**324 passed**); `.github/workflows/ci.yml` calls it — dormant until the repo
has a remote. 7 above-Core dead imports removed; no `app/core/**` change. Closes
D1's clean-venv-from-lock action. **O1 also closed 2026-09-08:**
`app/ops/logging_config.py` -- stdlib structured JSON logging to stdout/journald
(no dependency), per-request `request_id` + one `http_request` line, and a
`log_event` line at every governed-lifecycle boundary (4 mutating routes, the
CAP-04 loop, the agent adapter), correlated by action/execution/approval id.
`RMT_LOG_LEVEL` / `RMT_LOG_JSON`; rotation is journald's job (`DEPLOY.md` §5).
`test_logging_config.py` 16 tests; no `app/core/**` change. **D3 also closed
2026-09-08:** `projects/homelab-control-center/deploy/systemd/hardening.conf` --
a systemd drop-in (sandboxing + `MemoryMax=512M`/`CPUQuota`/`TasksMax` ceilings
+ restart backoff), **no code change**; `systemd-analyze security` 9.2 UNSAFE ->
4.1 OK (verified offline). Install is an operator step (`DEPLOY.md` §5.1). **V1 also closed 2026-09-08:**
`app/homelab/testing/test_e2e_docker.py` (`@pytest.mark.e2e`, `pytest.ini`
registers the marker) drives the **real** `DockerExecutionAdapter` against a
disposable `alpine` container -- fault -> observe -> held -> approve -> real
`docker restart` -> `verify_docker_execution` `verified_success` -> correlated
evidence; a 2nd test covers the real adapter-failure -> E3 path. Auto-skips
without Docker. Finding: `app/ops/execution_evidence.py` binds its own
`verification_storage` ref (now also patched in the isolation fixture); 2 stray
records cleaned from the dev-host `verifications.json`.
**R3 also closed 2026-09-08** (the last open P1): bare-host rebuild. The
canonical base systemd unit + the four non-secret drop-ins (`cap04-loop`,
`cap05-agent`, `bind-loopback`, `hardening`) are now captured in
`projects/homelab-control-center/deploy/systemd/` (+ `README.md`; secret
`auth.conf` stays out of git). `backend/scripts/rmt-rebuild.sh` drives the cold
start (prereqs -> `.venv` from `requirements.lock.txt` -> `rmt-evidence-restore.sh`
of an E5 backup -> `rmt_evidence_verify.py` -> full suite -> unit + drop-in
install -> `/health` poll), with `--drill DIR` doing it all against an rsync'd
copy + a throwaway instance and **zero** live-host changes. Runbook:
`docs/operations/RMT_PLATFORM_RECOVERY.md`. **Scratch-dir drill PASSED**: venv
from lock -> evidence restored -> verify `RESULT: OK` -> 342 passed -> throwaway
`:8011` `/health` `ok`; live `:8000` untouched. Recommended once: a real
from-cold VM rebuild (exercises the systemd/Caddy/cron steps the drill skips).
No `app/core/**` change; no code change. **P2 batch also closed 2026-09-08**
(all above-Core, no `app/core/**` change, full suite **365 passed**): **S5**
CORS from `RMT_CORS_ORIGINS` + scoped methods/headers; **S6** secrets pattern
documented + accepted by policy (`docs/operations/SECRETS.md` — no credential
exists yet); **S7** `app/ops/ratelimit.py` per-principal fixed-window limits on
`/execute` + `/agent/act*` → 429; **D4** `backend/scripts/rmt-watchdog.sh`
restarts on sustained-unreachable `/health`; **D6** `app/ops/runtime_info.py` —
`/health` `runtime` block + startup adapter-mismatch WARNING +
`docs/operations/PREREQUISITES.md`; **O4** `app/ops/metrics.py` + unauth
Prometheus `GET /metrics` (read-only, no dependency); **V3** `test_env_routes.py`
+ env routes now 503-not-500 when git/Docker absent; **V4**
`backend/scripts/rmt-smoke.sh` post-deploy gate. `RMT_PRODUCTION_READINESS.md`
§4 resynced — **34 READY / 0 PARTIAL / 0 GAP / 1 ACCEPTED (R4, no HA)**.
**Every P0, P1 and P2 production-readiness item is now closed.** Monitoring /
exercise calls now require a token header.
**Owner directive 2026-09-08: no Core modification or fix** — recorded
frozen-Core gaps get an above-Core mitigation or an explicit accept-and-record,
never a freeze deviation. CAP-04, CAP-05 (5A) and CAP-05 (5B) are all enabled on
the live server (2026-09-07); the CAP-04 loop is idle at `no_remediation` and
the agent surface sits at `0` grants. Do not begin implementation of a new
capability until the owner selects and authorizes it. Do not reopen C01–C07; do
not invent a new Core milestone (no C08).

**Tier 1 homelab-depth batch (T1-2 / T1-3 / T1-4) — DONE 2026-09-09**
(`docs/RMT_T1_BATCH_PROPOSAL.md`, APPROVED; above-Core, no `app/core/**` change,
full suite **388 passed**, Core intelligence **122** unchanged):
- **T1-2** `RMT_HOMELAB_DEPENDENCIES` — operator-declared dependency edges
  unioned into the static all-independent map (`app/homelab/dependencies.py`),
  so T13 escalation is activatable with a systemd drop-in, no redeploy;
  `GET /agent/status.dependency_map.sources` splits `static`/`env`/`core`. The
  real homelab still has no edges (ships unset). Live-exercised (declare →
  `start` on the depended-upon component escalates → unset → de-escalates).
- **T1-3** `app/homelab/continuation.py` — the above-Core Docker verify +
  executed-Learn closure now keys on `get_component_context(component) is not
  None` instead of `REMEDIATION_POLICY` membership; closes the recorded
  5B-exercise `dozzle` finding. No-context holds still pass straight through.
- **T1-4** `RMT_NOTIFY_FORMAT` (`generic`/`slack`/`ntfy`) shapes the existing
  webhook; new read-only `GET /ops/holds` (`app/ops/held_holds.py`) +
  `backend/scripts/rmt-escalate.sh` escalate a hold left `actionable` past a
  threshold or `expired` unapproved — out-of-process, no in-process timer (the
  300 s Core hold TTL is a recorded constraint the design works within).
Not deployed (safe defaults; additive route; cron-only script). **T1-1**
(broaden `REMEDIATION_POLICY`) is **DONE** (2026-09-11): `portainer` added as a
second independent, approval-gated component; live-demonstrated on an isolated
`:8001` instance (fault-inject → hold → approve → executed → verified_success
→ stood down), `uptime-kuma`/`dozzle` unaffected, `:8000` untouched. See
`docs/RMT_CAPABILITIES_EVIDENCE.md` §"C1 / T1-1". Tier 1 is now fully closed.
**C2** (second domain, D-1 Agent Governance Gateway) is **DONE** (2026-09-11):
a git-tag domain (create/remove in a dedicated scratch repo) proves the frozen
Core generalizes with **zero** `app/core/**` change — `propose_and_govern` now
resolves its adapter from `AgentIdentity.operational_context` instead of
always assuming Docker. Live-demonstrated: a benign agent tagged a release
end-to-end; an over-reaching agent was refused twice without ever reaching
governance; a rollback removal showed Core's own frozen risk engine correctly
flagging `remove` as high-risk on a resource type it had never seen. See
`docs/RMT_CAPABILITIES_EVIDENCE.md` §"RMT-CAP-06". One recorded, not-fixed
finding: `POST /homelab/approve`'s auto-verification is `ComponentContext`-only
(homelab-specific), so a held git-domain action doesn't auto-verify the way
homelab targets do — flagged, not addressed by C3 below.

**C3** (harden the agent surface) is **DONE** (2026-09-11): `POST
/agent/act/preview` resolves a proposal to its concrete action + predicted
outcome using the real frozen policy/risk/approval chain (already pure, no
Core change needed) with zero side effects; `record_learning` gained a
structured `rationale` field, closing a real gap where the Learn record never
captured *why* an action was proposed; a new consolidated adversarial suite
(`test_adversarial.py`, 20 cases) replaces scattered one-off coverage as the
standing gate for the agent surface. Depended on **A2** (CI gate activation),
also done this session — 9 pending commits pushed, CI run `34585062939` green
(480 passed, 0 skipped, real Docker e2e un-skipped on every push, not just
nightly). See `docs/RMT_CAPABILITIES_EVIDENCE.md` §"RMT-CAP-07".

`docs/RMT_IMPROVEMENT_ROADMAP.md` Phase C is now fully closed (C1, C2, C3 all
done). The `ComponentContext`-only continuation-verify gap noted above is
**also now closed** (2026-09-11): `app/homelab/continuation.py` resolves
verification from `ApprovalHold.adapter_name` (the frozen Core's own record
of what a hold was destined for) instead of a hardcoded `"docker"`, and the
attribution gate widened to cover any agent-originated hold
(`decision_id` prefix `"agent-"`), not just homelab `ComponentContext`
components. An arbitrary operator hold (neither) is unaffected — same
behavior as before. 1 new test + a fixture correction, 515 full suite
passing, no `app/core/**` change. See `docs/RMT_CAPABILITIES_EVIDENCE.md`
§"Continuation-path verification gap closed".

There is no more open, named finding on the record. Everything left in the
roadmap is "selected on demand" (Phase D is explicitly gated on needing an
audience beyond the owner).

**RMT-CAP-08 — productize the Agent Governance Gateway (2026-09-11):**
owner directive, "keep building toward something usable" — building a
product on the now-proven foundation, not proving the foundation further.
Closed the two gaps CAP-06 had named and accepted as limitations: authority
grants are now durable (`app/agent/authority.py`, backed by the same
`DurableStore` extension point six frozen-Core evidence stores already use —
a new table, `data/governance_evidence.db`, no `app/core/**` change; verified
across a simulated restart and, live, against the real evidence DB without
ever touching the running systemd service); and
`docs/operations/AGENT_API.md` is a real external integration guide (full
lifecycle, decision vocabulary, the evidence-receipt contract), linked from
`README.md`. 7 new tests, 522 full suite passing. Six existing test files
were re-isolated to guarantee `pytest` never wipes the real evidence DB — a
real risk the persistence change introduced and closed in the same pass, not
a residual one. Still deliberately deferred: a versioned external API, a
fuller multi-agent authority model, per-agent-class policy — no concrete
second caller yet to justify committing to a shape. See
`docs/RMT_CAPABILITIES_EVIDENCE.md` §"RMT-CAP-08".

**Tier 0 (operational readiness) is now fully closed** (`docs/RMT_ABOVE_CORE_ROADMAP.md`
§4/§9): **T0-1** SQLite evidence substrate (2026-09-09), **T0-2** genuine
fresh-host rebuild/recovery drill on a real LXD container (2026-09-12),
**T0-3** governed-lifecycle observability — approval-latency metrics +
dashboards note (2026-09-12), **T0-4** CI gate (2026-09-09), **T0-5** S4
Caddy/S3 separation-of-duties/S5 CORS-from-config finish — which also found
and immediately fixed a **live** credential exposure (`systemctl show -p
Environment` was printing the real `RMT_OPERATOR_TOKENS` to any local user;
moved to a systemd `LoadCredential=` secret file, tokens rotated, owner
confirmed the live migration complete) (2026-09-12). See
`docs/RMT_CAPABILITIES_EVIDENCE.md` §"T0-2"/"T0-3"/"T0-5" and the `HANDOFF.md`
session notes for each.

**T0-6 — public-showcase live exercise (2026-09-12), DONE:** before making
the repository public, ran the full Agent Governance Gateway lifecycle for
real against the **production** `:8000` service for the first time (CAP-06's
original live demo used an isolated `:8001`) — grant → preview → propose →
hold → human approval → execute → verify, in both directions (create +
remove a tag in the dedicated scratch repo), plus a refusal case (reused a
spent grant → `no_authority`) and unprompted risk-differentiated approval
reasoning (`create` vs `remove` got different `approval_reason` strings from
the same frozen policy engine). Corroborated independently of the API: git
tag state in the scratch repo before/after, and `journalctl`'s own
`homelab_approve` log lines matching the API's `action_id`/`execution_id`/
`approval_id` exactly. Config-only enablement of the pre-existing
conditional git adapter (`RMT_AGENT_GIT_REPO_PATH` via a new
`git-domain.conf` drop-in) — no `app/core/**` or `app/agent/**` change. See
`docs/RMT_CAPABILITIES_EVIDENCE.md` §"T0-6".

**Operator-token custody gap — CLOSED (2026-09-13, docs-only, no code
change):** during T0-6, the operator token rotated in T0-5 no longer matched
the live secret file (root cause not established — a second undocumented
rotation, or a copy error when it was first saved). Verified via SHA-256
hash comparison, never by exposing plaintext in-session; rotated fresh and
saved properly at the time. The gap — no durable record of *when* a token
was last confirmed working, only of when it was set — is now closed:
`docs/operations/DEPLOY.md` §4 requires one authenticated call immediately
after every rotation plus a timestamp-only record
(`/etc/rmt-control-center/operator_tokens.rotated_on`, no secret, outside
git); `docs/operations/SECRETS.md` cross-references the same requirement.

**Repository made PUBLIC (2026-09-12)**, after the secret audit and the
T0-6 exercise above. See the note at the top of §9.

**RMT-CAP-09 — Governed Operations Console (P-B): COMPLETED & VERIFIED
(2026-09-13).** Owner-approved (`docs/RMT_CAP_09_PROPOSAL.md`,
`docs/RMT_CAP_09_IMPLEMENTATION.md`). A real, read-only web console over the
authorization/approval/hold/audit/trace/verification evidence and
loop/agent status, with approve/reject for held items.
- **Backend:** `app/ops/evidence_chain.py` — read-only, fail-open end-to-end
  `evidence_chain(action_id|approval_id|execution_id)` returning the full
  Govern → Verify chain; `GET /ops/evidence` (operator-auth, 422 on
  none/multiple identifiers). No `app/core/**` change; no new mutation path.
- **Frontend:** `api/auth.ts` (client-side operator token, never logged),
  `api/governance.ts` (typed read-only client + `approveHomelabHold`, the
  documented superset of `/approve`), `types/governance.ts`,
  `components/GovernedConsole.tsx` (token gate → Holds queue with
  Approve/Reject → Verification ledger → Evidence-by-action → agent/SoD
  status), `App.tsx` view toggle, `vite.config.ts` dev proxies.
- **Validation:** 7 new backend tests; full backend suite **535 passed**;
  `tsc -b && vite build` clean; `oxlint` clean; `import app.main` clean; zero
  `app/core/**` diff. Committed in 5 reviewable slices.
- **Live validation — isolated `:8001` instance, live `:8000` untouched
  throughout:** fault-injected `uptime-kuma` (stopped it for real) →
  governed remediation held (`manual_approval_required`) → hold appeared via
  the exact `GET /ops/holds` call the console's Holds queue makes, with the
  real field names (`component`/`action_type`) the fixed table reads →
  approved via the exact `POST /homelab/approve` call the console's Approve
  button makes → executed or restart → `docker_verification_status:
  verified_success` → `GET /ops/evidence?action_id=` (the console's
  Evidence Chain view) resolved the complete chain: authorization → approval
  record → hold → audit → trace → both verifications
  (`observation_unavailable` Core + `verified_success` above-Core). PASS.
  `uptime-kuma` healthy after; `portainer`/`dozzle` untouched; live `:8000`
  loop kept cycling normally throughout; `:8001` stood down cleanly. (No
  browser was available in this shell to click through the compiled SPA
  directly — validated through the identical API calls the console's code
  makes, which is what a browser session would also produce.)
- See `docs/RMT_CAPABILITIES_EVIDENCE.md` §"RMT-CAP-09" for the full record.

**Next action for a new session (updated 2026-09-15):** use the checkpoint above.
The controlled governance exception and compatibility direction are approved for
implementation review; production-code implementation remains pending explicit
approval of the contract. Earlier domain/RBAC/console candidates are not the
current task.

**Next-capability shortlist review, 2026-09-20 (supersedes the "Next action"
paragraph above for the purpose of picking the next above-Core capability):**
the owner reviewed `docs/RMT_ABOVE_CORE_ROADMAP.md` Tier 2/3 with no
implementation performed. Budget Control bootstrap was explicitly declined —
seeding the deployed-but-unbootstrapped financial domain with fabricated data
would invert RMT's own risk-mitigation philosophy, so it stays unbootstrapped
until a genuine business use case exists. D-2 (Cloud/IaC Ops), D-3 (Kubernetes
Ops), and D-5 (Data/ML Ops) were set aside for the same reason: each needs a
real external system to govern against that isn't available here. That leaves
**P-A (policy-as-configuration)** and **P-C (evidence export/attestation
bundles)** as the only candidates needing no external infrastructure — both
operate purely on evidence/config already in the platform's own store. See
`docs/RMT_ABOVE_CORE_ROADMAP.md` §P-A/§P-C for full scope, and `HANDOFF.md`
§"Next-capability shortlist review" for the session record. Neither is
selected or authorized; this is a shortlist, not a decision. When a future
session picks up "what's next" for RMT, lead with P-A/P-C rather than
re-deriving the Tier 2/3 roadmap, unless the owner has since gained access to
external infrastructure/data that would unblock D-2/D-3/D-5, or a real Budget
Control use case has appeared.

**Selection update, 2026-09-20:** the owner selected **P-C — Evidence
export/attestation bundles** over P-A, reasoning: P-C is pure read-derivation
off the governed mutation path (reuses CAP-09's `evidence_chain()` unchanged),
while P-A would touch the live CAP-04 remediation-policy decision path and
carries higher scope-creep risk across three separate policy surfaces. The
proposal at `docs/RMT_CAP_11_PROPOSAL.md` (RMT-CAP-11) was drafted and
**APPROVED the same session.**

**RMT-CAP-11 implemented, 2026-09-20:** the approved P-C slice is implemented
above Core — `app/ops/attestation.py` (HMAC-SHA256 signed evidence bundles,
stdlib-only, wraps CAP-09's `evidence_chain()` unchanged), `GET
/ops/evidence/export` in `app/main.py` (operator-auth, ships disabled via
`RMT_ATTESTATION_EXPORT_ENABLED`, 503 without a configured
`RMT_ATTESTATION_SIGNING_KEY`), and `backend/scripts/rmt-attestation-verify.py`
(stdlib-only offline verifier). Full backend suite **657 passed, 0 skipped**;
`ruff`/`compileall`/`import app.main`/`git diff --check` all clean; zero
`app/core/**` diff. See `docs/RMT_CAPABILITIES_EVIDENCE.md` §"RMT-CAP-11" and
`HANDOFF.md` §"RMT-CAP-11 implementation and validation" for full evidence.
**Pushed + isolated live walkthrough DONE, 2026-09-20:** commits `f8b643b`
(proposal) and `a5a96a9` (implementation) are on `origin/master` (pre-push CI
gate green, 657 tests). An isolated instance (`:8002`, separate
`RMT_EVIDENCE_DB`, `RMT_RUNTIME_ENGINE=simulation`, throwaway signing key)
exported a signed bundle for a real governed action; `rmt-attestation-verify.py`
reported VALID with the right key, INVALID with the wrong key, and INVALID
after tampering one real evidence field. Live `:8000` was never interrupted
(same `MainPID`/`ActiveEnterTimestamp` before and after). **Live deployment
itself is handed off, not completed:** this session has no passwordless
`sudo` and cannot read/write the host's root-only
`/etc/rmt-control-center/` secrets directory (the harness also declined a
read of the existing `auth.conf` on credential-materialization grounds) — so
the actual signing-key file, drop-in install, `daemon-reload`, and restart
need the owner's own privileged action, per the same pattern
`docs/operations/DEPLOY.md` §1.2 already documents for operator tokens.
`deploy/systemd/attestation.conf.example` (committed) is the ready-to-install
non-secret template.

**RMT-CAP-11 CLOSED — live deployment verified, 2026-09-20.** The owner
performed the privileged install in their own terminal (generated the
production signing key, created the root-only secret file, installed the
drop-in, restarted). Live verification: unauthenticated export → 401;
authenticated with no identifier → 422 (confirms the flag + signing key are
correctly live, not misconfigured); a signed bundle exported for a real
production `execution_id` (`78eac35c-f4bf-4f96-b777-ea096fd5a783`) verified
**VALID** offline against the real production signing key. RMT-CAP-11 (P-C)
is now fully complete end-to-end: proposed → approved → implemented →
tested → isolated-exercised → deployed → live-verified. See
`docs/RMT_CAPABILITIES_EVIDENCE.md` §"RMT-CAP-11" and `HANDOFF.md`
§"RMT-CAP-11 live deployment" for the full record. **Next action for a new
session:** capability selection is open again — return to the P-A/P-C
shortlist discipline (§ above) or ask the owner what's next.

**Update 2026-11-21 — RMT-CAP-13 ENABLED on the live server (owner-authorized).**
Drop-in `rmt-control-center.service.d/cap13-reasoning.conf` (repo copy
`deploy/systemd/cap13-reasoning.conf`) sets `RMT_REASONING_ENABLED=true`,
`RMT_OPS_EVIDENCE_ENABLED=true` (CAP-09 evidence lookup, which the Explain panel
needs), and the shared LLM settings `RMT_AGENT_LLM_MODEL=qwen2.5:3b`,
`RMT_AGENT_LLM_MAX_TOKENS=1500`, `RMT_AGENT_LLM_TIMEOUT_SECONDS=180`. The model
settings are shared with CAP-05 5B, so the live LLM agent also moved off the
retired `deepseek-v4-flash:cloud` to local `qwen2.5:3b` (owner decision). The
proposal status now reads APPROVED (2026-10-08). The DRAFT-status and
deployed-dark notes in the 2026-11-14 checkpoint below are superseded. Also
2026-11-21: the platform stays on the VM; the laptop migration is paused and the
repo Caddyfile was reverted to the VM address (`5c754ae`). See HANDOFF.md.

**Capability selection, 2026-11-21:** the owner selected roadmap **P-A** as
**RMT-CAP-14 — Homelab Remediation Policy as Configuration (slice 1)** and
approved the proposal `docs/RMT_CAP_14_PROPOSAL.md` with D1–D4 as recommended
(refuse to start on an invalid file; TOML; file replaces the built-in policy;
empty policy allowed with a warning). Scope is the CAP-04 `REMEDIATION_POLICY`
only: the dependency map and loop thresholds were already configurable, and
the approval/risk policies are frozen Core. **CAP-14 slice 1 COMPLETE (2026-11-21):**
implemented (`08dcd0b`, log fix `a105d47`), isolated exercise PASS, deployed
live (`/etc/rmt-platform/remediation_policy.toml` = the example file, drop-in
`cap14-policy.conf`) and verified: loop status `policy_source: file`, startup
event in journald, behavior unchanged. Open: D5 (coding-agent risk rules as a
later slice) not approved; `GET /homelab/loop/status` is unauthenticated by
existing design (now also shows the policy path + hash) — owner decision if it
should require a token. **Next action:** capability selection is open again.

**Agent governance (dogfooding CAP-10 on this repo's coding agent), 2026-12-15:**
Phase 1 (hook hardening, `2573738`) and Phase 1b (agent-only token, per-route
auth on `/coding-agent/*`, fail-closed `sudo` rule; PR #48, `f8ea2c6`) are
merged and live on the laptop host since the owner's restart on 2026-12-15.
The operator token file was rotated and the legacy `claude-code` operator
identity removed; the agent holds only an agent token (propose + poll own
hold). Above Core only. **Open:** the agent account is in the `sudo` and
`docker` groups, so it can still reach every secret on the host — removing
that (or running the agent as a separate account) is an owner action; rule
false positives on heredoc/string text; stale pending holds; Phases 2–4 of
the plan (master ruleset, governed `github-merge` adapter, weekly hold
summary) not started. Details in `HANDOFF.md` 2026-12-15.

**Status checkpoint, 2026-11-14 (verified against `origin/master` `f52375b`,
GitHub, and the live host):**
- **RMT-CAP-13 slice 1 — Evidence-grounded incident explainer** is committed on
  `master` (`bbca393`, 2026-10-11): `backend/app/reasoning/**` (read-only, opt-in
  via `RMT_REASONING_ENABLED`, operator-auth gated; every claim must cite
  evidence records, uncited claims are dropped; advisory only, never reaches an
  execution path), 4 lines in `app/main.py`, and an "Explain this action" card in
  the governed console. No `app/core/**` change. Proposal:
  `docs/RMT_CAP_13_PROPOSAL.md`. **Live state:** the running service loads the
  code (`/ops/reasoning/*` routes present) but the unit does not set
  `RMT_REASONING_ENABLED`, so the capability is deployed dark. **Browser check
  of the Explain panel: done 2026-11-14** on an isolated instance (scratch DB
  copies, local `qwen2.5:3b`, headless Chromium; live `:8000` untouched) — all
  panel states render (cited explanation, `no_grounded_explanation`,
  `no_evidence`, disabled message). The panel sits behind the evidence lookup,
  so it also needs `RMT_OPS_EVIDENCE_ENABLED=true`, which was not seen in the
  live unit; model output is uneven and takes 30–50 s per explanation on CPU.
  Details in the `HANDOFF.md` 2026-11-14 section. **Not decided:** whether the
  proposal's `DRAFT` status
  line should now read approved — the owner's 2026-10-08 settling of open
  decisions and this commit disagree with that line; left unedited pending owner
  decision. The CAP-05 5B default model (`deepseek-v4-flash:cloud`) was retired
  upstream 2026-09-25; the isolated exercise used local `qwen2.5:3b`.
- **RMT-CAP-12 is Project Boundary**, a private prototype outside this repo; see
  the HANDOFF CAP-12 checkpoint. Do not infer it from the public roadmap.
- **GitHub:** CI green on `master` (`f52375b`). 0 open Dependabot security
  alerts: the four lockfile-only fix PRs were merged 2026-11-14 on owner
  authorization (#29 certifi 2026.10.18, #11 urllib3 2.8.0, #23 vite 8.3.5,
  #10 source-map-js 1.2.2). The live backend venv is reinstalled from
  `requirements.lock.txt` and the service was restarted 2026-11-14 20:46 UTC
  (`/health` 200), so the live backend runs the fixed versions.
  Later the same day, on owner authorization, the grouped minor/patch bumps
  were merged: #31 Python (24 updates, `7c1ccce`; supersedes the failing #28;
  fastapi 0.162.4, starlette 1.10.0, pydantic 2.14.3) and #15 npm (8 updates,
  `832d349`; rebased, frontend build and lint checked locally). CI green on
  `832d349`. The live venv was reinstalled again and the service restarted
  2026-11-14 23:09 UTC (`/health` ok, loop running, 52 routes); the live
  frontend was not rebuilt.
  7 Dependabot PRs remain open, all major-version or behavioural bumps
  (TypeScript 7, `@types/node` 26, Actions v7, Dozzle v8→v11, Python 3.15
  image, websockets 17) needing individual review.
- **Budget Control concurrency test fixed 2026-11-14 (`ccf6ff9`, test-only):**
  `test_concurrent_1500_commitments_produce_exactly_one_effect` was
  intermittent (about 1 run in 10) because it left thread ordering to chance;
  both observed loser outcomes (`adapter_failed_no_effect`,
  `blocked_before_execution`) are valid and exactly one commitment always
  landed. Each ordering now has its own deterministic test; the suite is 693
  tests. See `HANDOFF.md`.

## 13. Environment limitations vs genuine implementation gaps

- **Shell-dependent tooling.** Git and Docker availability depend on which shell
  the session runs in. A prior session ran inside an Ollama Snap confinement
  where the Docker socket returned `PermissionError(13)` and git was unavailable;
  in that context the RMT FastAPI backend (a normal host process) was the way to
  reach Docker. As of 2026-09-06 the working shell has **git functional** (HEAD =
  freeze commit `46a4441`) and **Docker reachable** (`docker_available()` → True;
  `get_containers()` → `portainer, dozzle, uptime-kuma`). Verify in the current
  shell rather than assuming either state.
- Docker is an above-Core adapter concern regardless of reachability; the Core
  must not hard-depend on it.
- **`httpx2` is installed** (test dependency) — HTTP route tests are possible.
- **Adapter selection is environment-sensitive:** `config/config.yaml` sets
  `runtime.engine: docker`, and `_resolve_adapter_name()` returns `"docker"` only
  when the Docker adapter is registered (i.e. `docker_available()` is True),
  otherwise the safe `simulation` adapter. Tests that exercise an executed path
  must mock the execution adapter rather than depend on ambient Docker (see the
  C07 `test_http_entrypoints.py` correction, 2026-09-06).
- Environment limitations must **not** automatically be classified as
  implementation defects.

## 14. Deferred issues — disposition recorded

> **Consolidated register:** `docs/RMT_FROZEN_CORE_DEBT.md` (roadmap A3) is the
> single authoritative table of every recorded frozen-Core gap — symptom, frozen
> `file:line`, above-Core compensating control, residual risk, and the concrete
> owner trigger to revisit. Every note below appears there once. Add a row there
> in the same change whenever a new frozen-Core gap is recorded.

- **`module_registry.register_module()`** — an **internal governed primitive**, not
  a bypass and not a missing Core requirement. Disposition recorded at C07 closure.
- **`execution/service.py::execute_action()`** — **unreachable dead-code
  housekeeping**, no C07 impact.
- Committed HTTP-route test evidence (existing public routes only) — recorded.
- **C07 freeze deviation #1 (COMPLETED, verified):** `platform_state` provider
  extraction removed the Core's direct `app.docker_api` dependency via a generic
  `PlatformStateProvider` protocol; Docker implementation moved outside Core
  (`app/docker_provider.py`). `/platform/state` contract preserved; 122 tests
  green. Adapter-decoupling #2–#18 remain DEFERRED under the owner REDUCE-SCOPE
  decision (see `docs/RMT_CORE_ADAPTER_DECOUPING.md`).
- G2 Core-boundary review record — recorded (PASS).
- **Frozen-Core note (recorded 2026-09-07, not fixed):**
  `approve_held_action` (`app/core/intelligence/actions/approval_service.py`)
  sets `hold.status = APPROVED/REJECTED` on the in-memory object but only
  persists the approval **record** store, never the approval **hold** store —
  so a resolved hold can read `pending` on disk after a process restart. The
  **record** store is authoritative on resolution. Surfaced by CAP-04's
  duplicate-hold guard, which now cross-checks the record store + hold TTL.
  Core is frozen; owner consideration only.
- **Frozen-Core note (recorded earlier, not fixed):** a *failed* adapter
  execution produces no verification evidence (AGENTS.md §11 lists it as a
  distinguishable outcome). Owner consideration only.

## 15. Rules for distinguishing FACT / DECISION / PROPOSAL / UNKNOWN

- **FACT:** established by repository/evidence (code, tests, recorded results).
- **DECISION:** a recorded architectural/scope decision (e.g., no HTTP evolution
  route; deny-only execution policy).
- **PROPOSAL:** a suggested change not yet accepted.
- **UNKNOWN:** not yet established by evidence; state it as unverified.
- Never silently convert assumptions into facts.

## 16. Rules for evaluating proposed Core changes

A proposed change may enter the remaining Core roadmap only if it closes a
verified gap against `RMT_CORE_TARGET_STATE.md`. Otherwise it is classified as
**ABOVE-CORE / DOMAIN**, **FUTURE**, or **NOT REQUIRED**. There is no C08; after
C07 the Core is complete or frozen.

## 17. Working / coordination method with the user

1. Read-only reconnaissance and contract review.
2. Verify claims against the repository and governing documents.
3. Propose the smallest bounded change; get explicit approval.
4. Implement; add tests; run the suite; report evidence.
5. Report files changed, results, deviations, and any conflicts.

## 18. Bootstrap instructions for a new technical session

1. Read `RMT_CONTEXT.md` first.
2. Read `HANDOFF.md` second.
3. Read `STEWARD.md` (session opener) and follow it.
4. Read the relevant governing documents.
5. Verify consequential claims against the repository.
6. Do NOT ask the user to reconstruct project status if the documents already
   establish it.
7. Do NOT ask "where are we?" or "what is next?" as the default.
8. State the verified understanding briefly.
9. Continue from the established next action.
10. If evidence conflicts with context, identify the conflict and resolve it
    using the governing documents/repository evidence.
11. Never silently convert assumptions into facts.

---

## Final boundary statements

- **Do not invent another Core milestone after C07.** C07 is the final finite
  Core validation/freeze stage. There is intentionally **no C08**.
- **Platform Freeze** occurs only after the Target State has been validated.
- Future work after Core Freeze is primarily above-Core/domain/product/
  integration/adapter/application work.
- The next phase is **not Core development** and must not reopen C01–C07. The
  next objective is the **First Real RMT Capability — Homelab Operations**: use
  the frozen Core as the intelligent control plane for the real homelab.
- Closed milestones must not be reopened without evidence.
- A useful capability is not automatically a Core requirement.
- Environment limitations must not automatically be classified as
  implementation defects.
- Repository evidence takes precedence over conversation memory.
- Governing documents take precedence over assumptions.
