# Growth Tracking

Automated weekly log of GitHub visibility/engagement stats for this repo,
appended by a scheduled Claude Code job. Each entry is a snapshot plus
week-over-week deltas versus the prior entry (first entry has no prior
baseline) and 1-2 concrete suggested actions for the human owner to take
outside GitHub.

## 2026-09-21

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-09-20T18:44:17Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic stats (views/clones/referrers/popular paths) were **not available this
run** — the `gh` CLI is not installed in this environment and the connected
GitHub MCP server has no traffic-API tool, so `traffic/views`, `traffic/clones`,
`traffic/popular/referrers`, and `traffic/popular/paths` could not be pulled.
Only repo metadata (stars/forks/topics/description) reachable through the MCP
server's `search_repositories` tool is logged this week. If this gap persists,
consider giving the automation direct `gh` access so traffic data can be
tracked going forward.

**Deltas vs. prior entry:** none — this is the first tracked entry (baseline).

**Suggested next actions (outside GitHub):**

1. **Write a short technical post** (dev.to or Hashnode) about the
   evidence export/attestation bundles feature just shipped this week
   (RMT-CAP-11 — see `docs/RMT_CAPABILITIES_EVIDENCE.md` and the `feat:
   implement RMT-CAP-11 evidence export/attestation bundles` commit).
   Frame it around the concrete hook: "what does an audit trail for an
   AI agent's actions actually look like?" and link the existing
   Git-tag walkthrough GIF/transcript already in the README
   (`docs/assets/agent-governance-demo.md`) as a live example rather than
   slides.
2. **Submit the project to Console.dev's tools directory**
   (https://console.dev/submit) — it's a curated engineering-tools
   newsletter/directory with good fit for the `policy-engine` /
   `control-plane` / `ai-governance` angle, and submission needs no
   credentials beyond a public form.

## 2026-09-28

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-09-26T00:53:25Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic stats (views/clones/referrers/popular paths) were again **not
available this run** — same gap as last week: no `gh` CLI and no
traffic-API tool on the connected GitHub MCP server. Only repo metadata
reachable through `search_repositories` is logged.

**Deltas vs. prior entry (2026-09-21):**

- Stars: 0 → 0 (no change)
- Forks: 2 → 2 (no change)
- Unique cloners / unique visitors: not computable — traffic data still
  unavailable both weeks.

Notably, both of last week's suggested actions were already acted on since
the last entry: `docs/promotion/technical-post-evidence-attestation.md`
(added 2026-09-26) and `docs/promotion/console-dev-submission.md` (added
2026-09-26) are finished drafts now sitting in the repo. Neither has
produced a visible star/fork bump yet, consistent with drafts that haven't
been published externally yet.

**Suggested next actions (outside GitHub):**

1. **Actually publish the two drafts already written** — post
   `docs/promotion/technical-post-evidence-attestation.md` to dev.to (or
   Hashnode), and send `docs/promotion/console-dev-submission.md` to
   Console.dev's submission form (https://console.dev/submit). Both pieces
   are finished; the writing is done, only the posting/sending is left, and
   that's the single highest-leverage action available right now.
2. **Submit a "Show HN" post** on Hacker News (https://news.ycombinator.com/submit)
   pointing at the repo, framed around the `experiments/` MCR 2.0 banking
   risk-control experiment shipped 2026-09-20 (tiered per-counterparty
   exposure/concentration caps, velocity limiting, sanctions screening, and
   an `attack_agent.py` proving 16 boundary/policy checks against a live
   stack with real accumulated ledger state) as the concrete, unusual
   technical hook — link the README's Git-tag walkthrough GIF as the "here's
   it actually running" proof rather than just prose.

## 2026-10-05

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-10-05T08:43:54Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic stats (views/clones/referrers/popular paths) were again **not
available this run** — same persistent gap: no `gh` CLI and no traffic-API
tool on the connected GitHub MCP server (confirmed again this week; the MCP
server exposes repo/PR/issue/commit/file tools but nothing under
`traffic/*`). Only repo metadata reachable through `search_repositories` is
logged. This gap has now held for three consecutive weeks with no change in
environment capability.

**Deltas vs. prior entry (2026-09-28):**

- Stars: 0 → 0 (no change)
- Forks: 2 → 2 (no change)
- Unique cloners / unique visitors: not computable — traffic data still
  unavailable all three weeks.

The repo itself moved a lot this week even though stars/forks didn't: PRs #6,
#7 and #8 merged today (2026-10-05), shipping a genuine one-command local
trial — `docker compose run --rm showcase` now builds and runs the full
governed-action walkthrough with zero setup (no Python, no manual venv, no
LLM, no secrets) — plus a new plain-language `GETTING_STARTED.md` and a
reworked frontend design system. This removes what was probably the biggest
friction point for a casual visitor: previously trying RMT meant a Python
venv and manual steps. None of last week's two suggestions (publishing the
dev.to draft / Console.dev submission, or a Show HN post) show any visible
effect yet in repo-observable signals (stars/forks still flat) — but that's
expected if they haven't been posted externally yet, which this automation
has no way to verify from inside GitHub.

**Suggested next actions (outside GitHub):**

1. **Post to r/selfhosted** (https://www.reddit.com/r/selfhosted/submit) now
   that there's a true one-command Docker trial to point at — this is new as
   of this week and wasn't true when earlier suggestions were written.
   r/selfhosted's audience specifically values "clone it, run one command, no
   cloud account" and the repo already carries the `homelab` topic and a live
   homelab domain to back it up. Suggested framing: "I built a governance
   gate that holds risky actions (yours or an AI agent's) for approval before
   they run — try it with `docker compose run --rm showcase`." Link straight
   to the Getting Started guide, not just the README.
2. **Finish `docs/promotion/why-i-built-rmt.md` before posting it anywhere.**
   It's a third drafted promotion piece (alongside the two from last week)
   but unlike those it still has unfilled `[OWNER: ...]` placeholders for
   personal facts this automation can't supply — it isn't publishable as-is.
   Once the owner fills those in, Indie Hackers
   (https://www.indiehackers.com/post) is a venue not yet tried: its
   "building in public" format fits a first-person origin story better than
   dev.to or Show HN, which are already earmarked for the more technical
   pieces.

## 2026-10-12

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-10-11T13:21:53Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data was **finally reachable this run** — `gh api` worked directly
against `/traffic/views`, `/traffic/clones`, `/traffic/popular/referrers`,
and `/traffic/popular/paths` (the prior three weeks' blocker, a missing
`gh` CLI / traffic-API tool, is resolved; the GitHub MCP server's
`get_me`/`search_repositories` tools still have no traffic endpoints, but
`gh api` itself is now usable from this environment). GitHub's traffic API
only reports a trailing 14-day window, so these are 2026-09-28 through
2026-10-11 totals, not since-last-entry totals:

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 2 (1 unique visitor) |
| Clones | 271 (117 unique cloners) |
| Top referrers | none recorded |
| Top popular path | `/rajab2030/rmt-platform` ("Overview"), 2 views / 1 unique |

**Deltas vs. prior entry (2026-10-05):**

- Stars: 0 → 0 (no change)
- Forks: 2 → 2 (no change)
- Unique cloners / unique visitors: not comparable to prior entries —
  this is the first week traffic data was actually available, so there is
  no like-for-like baseline yet. Next week's entry will be the first with a
  real week-over-week traffic delta.

Note on the clone number: 271 clones / 117 unique cloners over two weeks is
large relative to 0 stars and no recorded referrers. That pattern (high
clones, no stars, no referrer signal) is consistent with CI/bot/mirror
traffic (e.g. package indexers or dependency scanners cloning the repo)
rather than organic human interest, and shouldn't be read as a sign of
traction on its own — worth sanity-checking against any CI or bot activity
the owner knows about, but not something this automation can distinguish
further from GitHub's API alone.

On the repo side, `RMT-CAP-13 slice 1` shipped 2026-10-11: a read-only,
opt-in "evidence-grounded incident explainer" (`app/reasoning/`) that
generates an advisory explanation of a governed action where every claim
must cite an evidence record (uncited claims are dropped), gated behind
`RMT_REASONING_ENABLED` and operator auth, with a new "Explain this action"
card in the governed console frontend. It never touches `app/core` or any
execution path. Dependabot was also turned on this week (pip/npm/actions/
docker/compose version updates).

**Suggested next actions (outside GitHub):**

1. **Write a short piece specifically about the incident-explainer feature**
   (`RMT-CAP-13`, see `docs/RMT_CAP_13_PROPOSAL.md`) framed around the
   concrete LLM-safety angle: "how do you let an LLM explain a governance
   decision without letting it hallucinate the evidence?" — the
   cite-or-drop validation in `app/reasoning/validate.py` is a specific,
   demonstrable mechanism (not just a claim) that would land well on a
   venue like Hacker News or r/LocalLLaMA, both audiences that care about
   LLM-output grounding specifically rather than governance/DevOps framing
   used in earlier suggestions.
2. **Open a GitHub Discussion post explaining the clone-traffic anomaly
   investigation** (271 clones / 0 stars this window) as a short public
   note — even a one-paragraph "noticed higher-than-expected clone traffic,
   still figuring out the source" is a low-effort way to signal the repo is
   actively watched/maintained, and the repo already links
   `/discussions` from the README front matter.

## 2026-10-15

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-10-12T09:10:39Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-10-01 through 2026-10-14 — GitHub's
API only ever reports a rolling 14 days, so this window overlaps roughly 11
days with last entry's 2026-09-28–2026-10-11 window rather than being a clean
non-overlapping week):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 0 (0 unique visitors) |
| Clones | 208 (96 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | none recorded |

**Deltas vs. prior entry (2026-10-12):**

- Stars: 0 → 0 (no change)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 2 (1 unique) → 0 (0 unique) — down
- Clones (trailing 14d): 271 (117 unique) → 208 (96 unique) — down, but still
  consistent with the same non-organic pattern flagged last week (high clone
  volume, zero referrer signal, zero stars): likely CI/bot/mirror traffic,
  not a read on human interest either way.

No new commits landed in the repo this week — `git log` shows the last
substantive change is still `RMT-CAP-13 slice 1` (the evidence-grounded
incident explainer) from 2026-10-11, same as last entry. Neither of last
week's two suggestions (a CAP-13-focused technical piece for HN/r/LocalLLaMA,
or a GitHub Discussion post about the clone anomaly) show up as commits or
are otherwise verifiable from inside the repo, so this automation can't tell
whether they were acted on externally.

While checking the repo this run: the `docs/promotion/` directory holds
several finished, ready-to-post pieces that predate this tracking log and
have never been referenced in a prior week's suggestions —
`docs/promotion/social-posts.md` has had a complete, polished LinkedIn post
sitting finished since 2026-09-18 (confirmed in `docs/promotion/README.md` as
"no writing task remains for the owner"), and it has sat unposted through
every tracked week so far.

**Suggested next actions (outside GitHub):**

1. **Post the finished LinkedIn copy that's been sitting ready since
   2026-09-18** — `docs/promotion/social-posts.md` → the `## LinkedIn`
   section is a complete post (the agent-approval-hold hook, the Git-tag
   demo description, the explicit scope boundaries, and a link to
   https://rajab2030.github.io/rmt-platform/) with an attachment already
   named (`docs/assets/agent-governance-demo.gif`). It's the oldest
   fully-drafted, zero-remaining-effort asset in the repo and hasn't been
   suggested in any prior week's entry.
2. **Submit the repo to Lobsters** (https://lobste.rs/stories/new, tag it
   `security` or `programming`) — a technically-literate venue not yet
   tried in any prior suggestion. Pair it with the CAP-13 cite-or-drop
   grounding angle from last week's suggestion (`app/reasoning/validate.py`:
   an LLM-generated explanation where uncited claims are dropped before
   they reach the operator) since that piece still hasn't been written or
   posted anywhere external as far as this automation can tell.

## 2026-10-19

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-10-19T09:04:07Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-10-05 through 2026-10-18 — GitHub's
API only ever reports a rolling 14 days, so this window overlaps roughly 7-10
days with last entry's 2026-10-01–2026-10-14 window):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 0 (0 unique visitors) |
| Clones | 207 (93 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | none recorded |

**Deltas vs. prior entry (2026-10-15):**

- Stars: 0 → 0 (no change)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 0 (0 unique) → 0 (0 unique) (no change)
- Clones (trailing 14d): 208 (96 unique) → 207 (93 unique) — essentially flat
  (down 1 total / down 3 unique), still the same pattern flagged the last two
  weeks: nontrivial clone volume with zero referrer signal and zero stars,
  consistent with CI/bot/mirror traffic rather than a read on human interest.

Repo-side, the only commit since last entry is a `HANDOFF.md` checkpoint
(`docs: HANDOFF checkpoint for CAP-12 Project Boundary (2026-10-07)`,
pushed 2026-10-19) documenting a bounded, read-only security review of a
**private**, separately-hosted commercial prototype (`project-boundary-private`)
built above RMT — not a public RMT feature, so there is nothing new here to
promote externally. The last publicly-shippable feature remains CAP-13 (the
evidence-grounded incident explainer, 2026-10-11), already suggested twice
(2026-10-12, 2026-10-15) for an HN/r/LocalLLaMA piece and a Lobsters post;
this automation has no way to confirm whether either was acted on. A README
link/file-existence spot-check (LICENSE, README.ar.md, GETTING_STARTED.md,
the demo GIF/transcript, the showcase and local-trial READMEs, AGENT_API.md,
RMT_GUARANTEES.md) found everything present and no obviously broken link, so
no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Post the ready-made "Short post" copy** from
   `docs/promotion/social-posts.md` (the `## Short post` section — a single
   paragraph, zero additional writing) to X/Twitter or Mastodon. Every prior
   week's suggestions pointed at LinkedIn, Reddit, Hacker News, Lobsters,
   Console.dev, or Indie Hackers — X/Mastodon is the one ready-to-post channel
   this log has never suggested, and the copy already links
   https://rajab2030.github.io/rmt-platform/.
2. **Submit a "Show HN" post** (https://news.ycombinator.com/submit) framed
   specifically around CAP-13's cite-or-drop mechanism in
   `app/reasoning/validate.py` — an LLM-generated incident explanation where
   any claim lacking a cited evidence record is dropped before it reaches the
   operator. This is a different angle from the 2026-09-28 Show HN suggestion
   (which was framed around the MCR 2.0 banking experiment) and ties to the
   newest real shipped feature rather than repeating last week's Lobsters
   suggestion.

## 2026-10-26

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-10-25T01:44:38Z (Dependabot branch pushes only — `master`
has had no new commits since the 2026-10-19 entry; its head is still
`c3c105a`, last week's growth-tracking commit)

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic stats (views/clones/referrers/popular paths) were **not available
this run**. This session's GitHub access is scoped to the connected GitHub
MCP server's tool set only (no `gh` CLI, no direct REST calls permitted), and
that tool set has no `traffic/*` endpoint — the same structural gap seen in
the first three tracked weeks, recurring now after the one week (2026-10-12)
it was briefly reachable via `gh api`. Only repo metadata via the MCP
server's `search_repositories` tool is logged this week.

**Deltas vs. prior entry (2026-10-19):**

- Stars: 0 → 0 (no change)
- Forks: 2 → 2 (no change)
- Unique cloners / unique visitors: not computable — traffic data unavailable
  this run, as in the 2026-10-05/09-28/09-21 entries.

No application code changed since the 2026-10-19 entry — `master` is still at
the CAP-13 evidence-grounded incident explainer (2026-10-11) plus the
2026-10-19 HANDOFF checkpoint. The only repo activity this week is Dependabot:
three open dependency-update PRs (#15 npm minor/patch, #24 Dozzle image
v11.3.4, #25 Python minor/patch across 24 updates) and two already
closed/superseded ones (#21, #22); none merged. That's routine maintenance,
not a promotable change, so the newest externally-promotable thing in the
repo is still CAP-13 (`app/reasoning/validate.py`'s cite-or-drop evidence
grounding), already suggested twice (2026-10-12, 2026-10-19).
`docs/promotion/why-i-built-rmt.md` still carries unfilled `[OWNER: ...]`
placeholders and remains unpublishable as-is — unchanged for a third week.
No hygiene fix was made this run; a spot check of README links (badges,
Getting Started, demo GIF/transcript, promotion docs) found nothing broken.

**Suggested next actions (outside GitHub):**

1. **Post the finished "Community introduction" copy via r/selfhosted's New
   Project Megathread, not a standalone post.** `docs/promotion/social-posts.md`
   → the `## Community introduction` section is complete, ready-to-paste
   copy, but its own usage note flags that a standalone r/selfhosted
   submission needs project-age verification and should go through the
   subreddit's New Project Megathread when required — a distinction no
   prior week's suggestion called out (2026-10-05 suggested r/selfhosted
   only generically). This is the safer, rules-compliant version of that
   same suggestion, using copy that's still sitting unused.
2. **Publish `docs/promotion/technical-post-evidence-attestation.md` to
   Hashnode, not just dev.to.** The draft's own front matter already lists
   dev.to *or* Hashnode as acceptable destinations, but every prior mention
   of this draft in this log (2026-09-21, 2026-09-28) pointed only at
   dev.to, which this automation has no way to confirm was ever actually
   posted. Hashnode gives the same finished copy a second, zero-extra-writing
   channel if dev.to hasn't happened yet, or a second reach if it has.

## 2026-11-02

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-11-01T01:47:24Z (Dependabot branch pushes only — `master`
has had no new commits since the 2026-10-19 entry; its head is still
`433b7ed`, last week's growth-tracking commit)

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-10-19 through 2026-11-01 — `gh api`
was reachable again this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 0 (0 unique visitors) |
| Clones | 116 (46 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | none recorded |

**Deltas vs. prior entry (2026-10-26):**

- Stars: 0 → 0 (no change, six consecutive tracked weeks now)
- Forks: 2 → 2 (no change)
- Traffic wasn't reachable last week, so the nearest real comparison is the
  2026-10-19 entry: Views 0 (0 unique) → 0 (0 unique), no change. Clones 207
  (93 unique) → 116 (46 unique) over the equivalent trailing-14-day window —
  down roughly 44% on total clones and 51% on unique cloners. Still zero
  recorded referrers alongside nontrivial clone volume, the same pattern
  flagged in three prior entries (2026-10-12, 2026-10-15, 2026-10-19) as more
  consistent with CI/bot/mirror traffic than organic human interest, so this
  drop isn't read as a loss of real audience — there's no evidence there was
  one to lose.

No application code has changed on `master` since the 2026-10-19 entry — the
newest shippable feature remains `RMT-CAP-13` (the evidence-grounded incident
explainer, `app/reasoning/validate.py`'s cite-or-drop grounding, 2026-10-11),
already suggested three times for external posting (2026-10-12, 2026-10-15,
2026-10-19). The visible repo activity this week is entirely Dependabot: the
open dependency-PR backlog has grown from 3 (last entry) to 12 open PRs
(#10–#13, #15–#17, #19, #23, #26–#28), none merged — routine and out of this
automation's scope to act on, but worth the owner's attention since it's now
a real backlog rather than a handful of updates.
`docs/promotion/why-i-built-rmt.md` still carries unfilled `[OWNER: ...]`
placeholders (personal background, byline) and remains unpublishable as-is —
unchanged for a fourth week. A spot check of the README badge and topics
found nothing broken; no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Submit RMT to a curated LLMOps/agent tooling list via PR** —
   `tensorchord/Awesome-LLMOps` (https://github.com/tensorchord/Awesome-LLMOps)
   is a maintained, actively-starred "awesome list" with a governance/
   observability section that fits the `policy-engine` / `ai-governance` /
   `control-plane` topics directly. No prior week has suggested a curated-list
   PR; it needs no credentials beyond opening a PR on someone else's public
   repo, and discovery-by-list is a different channel than anything tried so
   far (newsletters, forums, social posts).
2. **Post the ready "Short post" copy to Fosstodon, not generic
   Twitter/Mastodon.** `docs/promotion/social-posts.md` → `## Short post` is
   already-written, zero-extra-writing copy; 2026-10-19 suggested posting it
   to "X/Twitter or Mastodon" generically, but Fosstodon
   (https://fosstodon.org) is a FOSS/self-hosted-focused instance that matches
   the repo's `homelab` topic and self-hosted-trial angle (the one-command
   `docker compose run --rm showcase` walkthrough) more specifically than a
   generic social post would.

## 2026-11-09

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-11-08T01:44:44Z (Dependabot branch pushes only — `master`
has had no new commits since the 2026-11-02 entry; its head is still
`a655f05`, last week's growth-tracking commit)

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-10-26 through 2026-11-08 — `gh api`
was reachable again this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 0 (0 unique visitors) |
| Clones | 91 (38 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | none recorded |

**Deltas vs. prior entry (2026-11-02):**

- Stars: 0 → 0 (no change, seven consecutive tracked weeks now)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 0 (0 unique) → 0 (0 unique) (no change)
- Clones (trailing 14d): 116 (46 unique) → 91 (38 unique) — down roughly 22%
  on total clones and 17% on unique cloners. Still zero recorded referrers
  alongside nontrivial clone volume, the same pattern flagged in four prior
  entries (2026-10-12 through 2026-11-02) as more consistent with CI/bot/
  mirror traffic than organic human interest.

No application code has changed on `master` since the 2026-10-19 entry — the
newest shippable feature remains `RMT-CAP-13` (the evidence-grounded incident
explainer, `app/reasoning/validate.py`'s cite-or-drop grounding, 2026-10-11),
now unpromoted externally (as far as this automation can verify) for four
straight weeks despite four separate posting suggestions aimed at it
(2026-10-12, 2026-10-15, 2026-10-19, and indirectly 2026-10-26/11-02 via
ready-made social copy). The open Dependabot PR backlog shrank from 12 (last
entry) to 7 open PRs (#15, #19, #23, #27, #28, #29, #30) — five were closed as
superseded by newer version bumps rather than merged, so this is Dependabot
self-maintenance, not a merge the owner made.
`docs/promotion/why-i-built-rmt.md` still carries unfilled `[OWNER: ...]`
placeholders (4 occurrences) and remains unpublishable as-is — unchanged for a
fifth week. A spot check of the README license badge and repo topics found
nothing broken; no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Submit RMT to `e2b-dev/awesome-ai-agents`** (https://github.com/e2b-dev/awesome-ai-agents,
   PR against its open-source-projects list, or its linked submission form) —
   a actively-maintained, agent-specific awesome list (distinct from the
   LLMOps-focused `tensorchord/Awesome-LLMOps` suggested 2026-11-02) whose
   audience is specifically people evaluating AI agent frameworks and
   tooling, a tighter fit for the `ai-agents` / `llm-agents` /
   `agent-governance` topics than a general LLMOps list.
2. **Submit the CAP-13 cite-or-drop story to Changelog News**
   (https://changelog.com/news/submit) — a developer-news aggregator with
   human editors (sign-in required to submit, no API credentials needed) that
   hasn't been tried in any prior week. Frame it the same way as the
   2026-10-19 HN suggestion that still has no confirmed external post:
   `app/reasoning/validate.py` drops any LLM-generated claim in an incident
   explanation that isn't backed by a cited evidence record, before it
   reaches the operator.

## 2026-11-16

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-11-15T01:43:57Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-11-01 through 2026-11-14 — `gh api`
was reachable again this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 1 (1 unique visitor) |
| Clones | 135 (46 unique cloners) |
| Top referrers | github.com — 1 view, 1 unique |
| Top popular paths | `/rajab2030/rmt-platform` ("Overview") — 1 view, 1 unique |

**Deltas vs. prior entry (2026-11-09):**

- Stars: 0 → 0 (no change, ten consecutive tracked weeks now)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 0 (0 unique) → 1 (1 unique) — first nonzero view this
  log has recorded in several weeks, and the first time a referrer
  (github.com) has shown up at all; still a single visit, not yet a trend.
- Clones (trailing 14d): 91 (38 unique) → 135 (46 unique) — up roughly 48% on
  total clones and 21% on unique cloners, reversing the three-week decline
  seen across the 2026-10-19 through 2026-11-09 entries. Still no non-GitHub
  referrer recorded, so this remains more consistent with automated/CI
  cloning than a confirmed organic uptick.

Unlike the three prior entries (2026-10-26, 2026-11-02, 2026-11-09), which
found `master` untouched by real commits (Dependabot-only weeks), this week
had genuine application and operations activity: the open Dependabot
security-alert backlog was cleared from 10 (including one critical `certifi`
CVE) to **0 open alerts** — four lockfile-only PRs (#10 source-map-js, #11
urllib3, #23 vite, #29 certifi) were reviewed and owner-authorized, merged,
and followed by a live backend redeploy and restart (`/health` 200, 52
routes). Two grouped Dependabot update PRs (#31 python-minor-patch, 24
updates including fastapi/starlette/pydantic/uvicorn bumps; #15
npm-minor-patch, 8 updates) were then merged after local verification
(`pip check`, `npm ci && npm run build && npm run lint`, CI green), followed
by a **second** same-day backend redeploy — two live restarts in one day,
both healthy, no downtime reported. Separately, **CAP-13's "Explain this
action" panel was browser-tested end-to-end for the first time**
(2026-11-14, isolated instance, headless Chromium): all panel states
rendered correctly across four real governed actions (failed,
verification-failure, clean, mixed) plus the unknown-id and flag-off cases,
running entirely on a local `qwen2.5:3b` model at 30-50s per explanation.
The feature is now validated but still deployed dark in production
(`RMT_REASONING_ENABLED` unset on the live unit, and the panel also needs
`RMT_OPS_EVIDENCE_ENABLED=true` to be reachable at all — a dependency not
previously confirmed). The CAP-13 proposal doc header still says DRAFT. A
Budget Control concurrency test was also hardened this week (pinned
interleaving in the concurrent-commitment test) — internal test-quality
work, not externally promotable on its own.
`docs/promotion/why-i-built-rmt.md` still carries unfilled `[OWNER: ...]`
placeholders and remains unpublishable as-is — unchanged for a sixth
tracked week, so it is not suggested again this run. A spot check of the
README license badge (links to `LICENSE`, present) and repo topics found
nothing broken; no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Post to r/LocalLLaMA specifically** (https://www.reddit.com/r/LocalLLaMA/submit)
   with the concrete local-inference data point from this week's browser
   validation: CAP-13's incident explainer runs entirely on a local
   `qwen2.5:3b` model (no cloud LLM), takes 30-50s per explanation on CPU,
   and drops any claim it can't cite to a specific evidence record (with a
   real example: the verification-failure case produced
   `no_grounded_explanation` because its one claim got dropped). Prior weeks
   suggested CAP-13 for HN, Lobsters, and Changelog News generically; this is
   the first suggestion aimed at r/LocalLLaMA by name, whose audience cares
   specifically about local-model inference numbers like these.
2. **Submit to the DevOps Weekly newsletter** (https://www.devopsweekly.com/,
   via its submission/contact link) — a curated weekly newsletter not yet
   tried in any prior week, and a strong fit for this week's concrete
   operational story: clearing a 10-alert security backlog (including one
   critical CVE) via reviewed, verified (`pip check`, `npm ci`/build/lint,
   CI-green) merges, followed by two same-day zero-downtime production
   redeploys. This is an operations/supply-chain hygiene angle distinct from
   every prior suggestion, which have all centered on CAP-13 or the
   one-command Docker trial.

## 2026-11-23

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-11-22T01:43:36Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-11-09 through 2026-11-22 — `gh api`
was reachable again this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 5 (4 unique visitors) |
| Clones | 208 (78 unique cloners) |
| Top referrers | github.com — 1 view, 1 unique |
| Top popular paths | `/rajab2030/rmt-platform` ("Overview") — 2 views, 2 unique; also `docs/RMT_GUARANTEES.md`, `docs/RMT_THREAT_MODEL.md`, and `tools/claude-code-guard/README.md` each at 1 view / 1 unique |

**Deltas vs. prior entry (2026-11-16):**

- Stars: 0 → 0 (no change, eleven consecutive tracked weeks now)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 1 (1 unique) → 5 (4 unique) — up 4 views / 3 unique
  visitors, the highest view count this log has recorded; still a small
  absolute number, but the first week with more than one distinct
  visitor, and the first week popular-paths shows anything beyond the repo
  root (two specific doc pages plus a tool README were actually opened,
  which reads as a real person browsing rather than just landing on the
  front page).
- Clones (trailing 14d): 135 (46 unique) → 208 (78 unique) — up roughly 54%
  on total clones and 70% on unique cloners, continuing the rebound from
  2026-11-09's low point. Still only one referrer recorded (github.com), so
  the clone volume's source composition (bot/CI vs. organic) remains
  unconfirmed either way, consistent with every prior entry's caveat.

Repo-side, this was the most substantial shipping week in the tracked log:
**RMT-CAP-14** (homelab remediation policy as configuration, roadmap P-A
slice 1) went from proposal to approved to implemented to live-verified, all
in one session (2026-11-21). It lets an operator change what the CAP-04
operational loop may remediate — which service, when, and how — by editing a
validated TOML config file and restarting, with no code edit, while making it
structurally impossible to load a policy that leaves the existing safe
envelope (every entry stays independent and approval-gated). Confined to
`app/homelab/**` plus one read-only status field and a new stdlib-only
checker script — no Core change, no reopening of the frozen-Core boundary.
This is a concrete, demonstrable mechanism (not just a claim) and hasn't been
suggested externally in any prior week.
`docs/promotion/why-i-built-rmt.md` was not re-checked this run (no change
expected; not worth re-flagging an eighth week in a row). A spot check of
README-referenced files (LICENSE, README.ar.md, GETTING_STARTED.md, the demo
GIF/transcript, the showcase and local-trial READMEs, AGENT_API.md,
RMT_GUARANTEES.md, RMT_THREAT_MODEL.md) and repo topics found everything
present and no broken link — no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Write a short piece specifically about CAP-14's "impossible to load an
   unsafe policy" design** — the concrete hook is that the config loader
   refuses to start on an invalid file and enforces the existing safe-envelope
   constraints (`docs/RMT_T13_DISPOSITION.md`) at load time, so a bad edit
   can't silently widen what an autonomous remediation loop is allowed to do.
   This is a different angle from every CAP-13 suggestion so far (LLM
   grounding) and fits r/sysadmin or r/homelab well, since the feature is
   literally "configure what your homelab automation may touch without
   redeploying code" — a practical, homelab-specific story this log hasn't
   pointed at that audience before.
2. **Submit the repo to the Self-Hosted Weekly newsletter**
   (https://selfh.st/newsletter/, via its submission link) — distinct from
   r/selfhosted (already suggested 2026-10-05/10-26) and from DevOps Weekly
   (suggested 2026-11-16); Self-Hosted Weekly's audience overlaps directly
   with the `homelab` topic and CAP-14's "govern your own homelab automation"
   framing, and submission needs no credentials beyond a public form.

## 2026-11-30

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-11-29T01:43:35Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-11-15 through 2026-11-28 — `gh api`
was reachable again this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 4 (3 unique visitors) |
| Clones | 347 (124 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | `/rajab2030/rmt-platform` ("Overview"); `docs/RMT_GUARANTEES.md`; `docs/RMT_THREAT_MODEL.md`; `tools/claude-code-guard/README.md` — each 1 view / 1 unique |

**Deltas vs. prior entry (2026-11-23):**

- Stars: 0 → 0 (no change, twelve consecutive tracked weeks now)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 5 (4 unique) → 4 (3 unique) — down slightly, back in
  the same low-single-digit range seen most weeks before 2026-11-23's spike.
- Clones (trailing 14d): 208 (78 unique) → 347 (124 unique) — up roughly 67%
  on total clones and 59% on unique cloners, the highest clone figures this
  log has recorded. The lone referrer (github.com) from last entry dropped to
  none recorded this week, so there is still no non-GitHub traffic source
  evidence behind the clone volume — consistent with the CI/bot/mirror
  explanation flagged repeatedly since 2026-10-12 rather than a real surge in
  interest.
- Popular paths: the exact same four paths as last entry (Overview,
  `RMT_GUARANTEES.md`, `RMT_THREAT_MODEL.md`, `tools/claude-code-guard/README.md`),
  each still at 1 view / 1 unique — the first time this log has seen the same
  specific path set repeat across two consecutive weeks, which reads more
  like one recurring automated crawler/indexer hitting a fixed set of pages
  than two different human visitors landing on the same four documents.

Repo-side, this was a quiet week for application code — all of `#10`-`#38`
on `master` since the 2026-11-23 entry are Dependabot version bumps (npm,
pip, GitHub Actions, the quickstart Python base image, the Dozzle container
image) — but two non-Dependabot commits shipped a real, visible change: the
project adopted an **official RMT logo** for the first time (`docs(brand):
adopt official RMT logo` and `docs(brand): add vector (SVG) RMT logo`,
2026-11-24). `docs/assets/brand/` now holds the master image, banner,
square marks, and a vector SVG cropped from the owner-supplied original; the
README (English and Arabic), the project website header, and both HTML
pages' favicons/apple-touch-icons were updated to use it. No backend,
frontend application, or Core file changed. This is the first time the
project has had a consistent visual identity across the README, the website,
and browser tab icons rather than no logo at all. A spot check of
README-referenced files and links (LICENSE, README.ar.md,
GETTING_STARTED.md, the demo GIF/transcript, the new brand assets
themselves, `docs/index.html`/`docs/agent-action-audit-trail.html`,
`docs/site.css`, the showcase/local-trial READMEs, `AGENT_API.md`,
`RMT_GUARANTEES.md`, `RMT_THREAT_MODEL.md`) and repo topics found everything
present and no broken reference — no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Re-attach the new banner image to the already-written social copy
   before posting it.** `docs/promotion/social-posts.md`'s `## LinkedIn` and
   `## Community introduction` sections still point only at
   `docs/assets/agent-governance-demo.gif` as the attachment — written
   2026-09-18, before the project had any logo at all. Now that
   `docs/assets/brand/rmt-logo-banner.jpg` exists (added this week), pairing
   it as a header image alongside (not instead of) the demo GIF gives the
   same zero-extra-writing post copy a more polished, recognizable look the
   first time it's actually published — no prior week's suggestion has
   pointed at this, since the asset didn't exist until 2026-11-24.
2. **Submit RMT to the `awesome-selfhosted/awesome-selfhosted` list via PR**
   (https://github.com/awesome-selfhosted/awesome-selfhosted) — a large,
   actively-maintained curated list whose audience and categories
   (self-hosted infrastructure, monitoring/automation tooling) line up
   directly with the repo's `homelab` topic and CAP-14's "govern your own
   homelab automation" story. Distinct from the two agent/LLMOps-focused
   awesome-lists already suggested (`tensorchord/Awesome-LLMOps` 2026-11-02,
   `e2b-dev/awesome-ai-agents` 2026-11-09) and from the newsletter
   submissions already suggested (DevOps Weekly 2026-11-16, Self-Hosted
   Weekly 2026-11-23) — a PR-based discovery channel not yet tried.

## 2026-12-07

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-12-06T01:42:48Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-11-23 through 2026-12-06 — `gh api`
was reachable this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 0 (0 unique visitors) |
| Clones | 333 (123 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | none recorded |

**Deltas vs. prior entry (2026-11-30):**

- Stars: 0 → 0 (no change, thirteen consecutive tracked weeks now)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 4 (3 unique) → 0 (0 unique) — back down to zero,
  losing both the small view bump and the two specific-doc-page popular
  paths seen the last two entries; no referrer or path data recorded at
  all this week.
- Clones (trailing 14d): 347 (124 unique) → 333 (123 unique) — essentially
  flat (down ~4% total, down 1 unique cloner), after last entry's
  highest-ever clone figures. Still no referrer evidence behind the volume,
  consistent with the CI/bot/mirror explanation flagged repeatedly since
  2026-10-12 rather than a read on organic interest either way.

Repo-side, this was another Dependabot-dominated week on `master` (#41-#44:
Dozzle image bump, `actions/setup-python` bump, and the npm- and
python-minor-patch groups), but unlike a routine merge-and-forget week, all
four were reviewed, owner-authorized, and followed through to live
verification, each recorded as its own `HANDOFF.md` checkpoint
(2026-12-03): the Dozzle container was actually upgraded live from v8 to
v11.5.0, the backend venv was reinstalled and the service restarted, the
frontend was redeployed to a specific release (`b8043584d354`), and a
follow-up fix keeps frontend release directories root-owned rather than
owned by the deploying user. No application feature code changed — this is
operational discipline (dependency bumps verified against the real running
homelab stack, not just merged and left) rather than a new capability to
promote on its own. A spot check of README-referenced files (LICENSE,
README.ar.md, GETTING_STARTED.md, the demo GIF/transcript, the showcase and
local-trial READMEs, `AGENT_API.md`, `RMT_GUARANTEES.md`,
`RMT_THREAT_MODEL.md`, the brand SVG logos) and repo topics found everything
present and no broken reference — no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Write a short "dogfooding" post about governing your own maintenance,
   not just demo actions** — the concrete hook is this week's own
   `HANDOFF.md` trail: four Dependabot PRs reviewed and authorized by a
   human, then a live Dozzle v8→v11.5.0 upgrade, a backend venv
   reinstall/restart, and a frontend redeploy to a named release, each one
   recorded as its own checkpoint rather than a silent `git pull && restart`.
   Frame it as "what it looks like when the thing enforcing approval holds
   on *other* actions also has its own routine ops held to the same
   discipline." r/devops (https://www.reddit.com/r/devops/submit) is a good
   fit and hasn't been suggested by name in any prior week (distinct from
   r/selfhosted, r/LocalLLaMA, and r/sysadmin/r/homelab, already used).
2. **Submit to Hacker Newsletter** (https://hackernewsletter.com/submit) — a
   long-running, broad developer-audience weekly digest with a public
   submission form, distinct from the two narrower newsletters already
   suggested (DevOps Weekly 2026-11-16, Self-Hosted Weekly 2026-11-23). Pair
   it with the CAP-14 "configure what your homelab automation may touch"
   angle from 2026-11-23, which still has no confirmed external post as far
   as this automation can tell — it's a stronger standalone hook than this
   week's routine-maintenance story for a general audience.

## 2026-12-10

**Repo:** rajab2030/rmt-platform
**Description:** Policy checks, approval holds, and execution evidence for AI-agent actions. Includes a local Git-tag walkthrough.
**Last push:** 2026-12-08T10:34:37Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-11-25 through 2026-12-08 — `gh api`
was reachable this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 0 (0 unique visitors) |
| Clones | 228 (90 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | none recorded |

**Deltas vs. prior entry (2026-12-07):**

- Stars: 0 → 0 (no change, fourteen consecutive tracked weeks now)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 0 (0 unique) → 0 (0 unique) (no change)
- Clones (trailing 14d): 333 (123 unique) → 228 (90 unique) — down roughly
  32% on total clones and 27% on unique cloners, after last entry's
  near-record figures. Still no referrer evidence behind the volume,
  consistent with the CI/bot/mirror explanation flagged repeatedly since
  2026-10-12 rather than a read on organic interest either way.

Repo-side, the newest commit is `feat(coding-agent): harden the CAP-10 guard
(agent governance phase 1)` (2026-12-08) — above-Core only, no `app/core`
change. It extends the hook that reviews this repo's own coding agent before
its most consequential actions: new command rules cover pushes to
master/main (including an undeterminable-branch case, which now defaults to
holding for review), remote branch/tag deletion, `gh pr merge`, `caddy
reload`, `docker compose down -v`, and `restore-volume.sh`; file-edit rules
now also cover Edit/Write/MultiEdit/NotebookEdit targets (symlink-resolved),
holding edits to the frozen Core, the guard's own config, `.env` files, and
CI/git-hook files; and every fail-open is now appended to a local JSONL log
so the bypass rate can be measured going forward. This is a concrete,
demonstrable "the agent that edits this repo is itself held to the same
approval-hold discipline as the actions it governs" story, distinct from
every prior week's CAP-13/CAP-14 feature angles. Three Dependabot bumps
(`amir20/dozzle`, npm-minor-patch, python-minor-patch) also merged this week
alongside it. A spot check of README-referenced files (LICENSE,
README.ar.md, GETTING_STARTED.md, the demo GIF/transcript, the showcase and
one-command-trial READMEs, `AGENT_API.md`, `RMT_GUARANTEES.md`, the brand
SVG logos, the quickstart README) and repo topics found everything present
and no broken reference — no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Write a short piece about governing the agent that governs the repo** —
   the concrete hook is this week's own CAP-10 guard hardening
   (`.claude/hooks/coding_agent_guard.py`): a coding agent working on RMT's
   own codebase is now held for review before pushing to master, deleting a
   remote tag/branch, merging its own PR, or editing the frozen Core or the
   guard's own config — and every time the hook fails open, that's now
   logged so the bypass rate is measurable rather than assumed. This is a
   sharper, more self-referential version of 2026-12-07's "dogfooding" r/devops
   suggestion (which focused on dependency-bump ops, not agent self-governance)
   and fits r/devops or r/LocalLLaMA's "agentic coding" threads better than
   either of those weeks' angles.
2. **Submit the repo to the Console.dev tools directory again with the CAP-10
   guard as the lead feature** (https://console.dev/submit) — Console.dev was
   suggested once before (2026-09-21) around the evidence-export feature with
   no confirmed submission; resubmitting (or submitting for the first time if
   that never happened) with the newer, more concrete "agent governs its own
   coding agent" angle is a stronger fit for a tools-directory audience that
   specifically curates developer/AI-agent tooling.

## 2026-12-14

**Repo:** rajab2030/rmt-platform
**Description:** A free "ask me first" layer for AI agents: risky actions wait for your yes, and every action leaves a record you can check. 2-minute local demo.
**Last push:** 2026-12-13T01:42:59Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 2 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-11-30 through 2026-12-13 — `gh api`
was reachable this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 0 (0 unique visitors) |
| Clones | 294 (125 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | none recorded |

**Deltas vs. prior entry (2026-12-10):**

- Stars: 0 → 0 (no change, fifteen consecutive tracked weeks now)
- Forks: 2 → 2 (no change)
- Views (trailing 14d): 0 (0 unique) → 0 (0 unique) (no change, third
  zero-view week in the last four entries)
- Clones (trailing 14d): 228 (90 unique) → 294 (125 unique) — up roughly 29%
  on total clones and 39% on unique cloners. Still no referrer evidence
  behind the volume, consistent with the CI/bot/mirror explanation flagged
  repeatedly since 2026-10-12 rather than a read on organic interest either
  way.

Repo-side, this was the biggest week in the tracked log: **RMT shipped its
first versioned release, v0.1.0** (tag pushed, `docs/releases/v0.1.0.md`
finalized 2026-12-12), alongside a cluster of changes aimed squarely at
lowering the barrier to actually trying it — the README and homepage were
rewritten in plain language with an in-browser replay of the demo walkthrough
(`docs: plain-language README and homepage with in-browser demo replay`,
2026-12-11, Arabic README kept in sync the same day), a new
`quickstart/run-demo-windows.ps1` lets Windows users run the full demo with
just Python 3.12 and Git — no Docker required — and the homepage picked up a
"free setup help" offer for anyone who gets stuck. Separately,
`feat(coding-agent): agent-only token and fail-closed sudo (agent governance
phase 1b)` (#48, 2026-12-11) hardens the same self-governing coding-agent
guard highlighted in last week's entry: the guard's own authority token is
now agent-only-scoped, and a `sudo` escalation check that can't be evaluated
now fails **closed** (holds for review) rather than failing open. All of
this landed above Core, no `app/core` change. A spot check of
README-referenced relative links (README.md, README.ar.md, and
`docs/releases/v0.1.0.md`) found no broken paths, and repo topics are
unchanged and complete — no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Launch v0.1.0 on Product Hunt** (https://www.producthunt.com/posts/new)
   — never suggested in any prior week, and this is the first week the repo
   actually has what Product Hunt's audience expects: a tagged first release,
   a try-it path that needs nothing but Docker, *and* a no-Docker path
   (`quickstart\run-demo-windows.ps1`) for anyone who doesn't want to install
   it, plus an in-browser replay for people who just want to watch before
   trying anything locally. Lead with "the first release of a free layer that
   makes risky AI-agent actions wait for your yes" rather than any single
   feature.
2. **Post the agent-only-token / fail-closed-sudo hardening (#48) to
   r/netsec** (https://www.reddit.com/r/netsec/submit) — a security-focused
   audience this log hasn't pitched to before (distinct from r/devops,
   r/LocalLLaMA, r/selfhosted, and the awesome-list PRs already suggested).
   The concrete hook: when the check that decides whether an AI agent may run
   `sudo` can't be evaluated, it now holds for review instead of letting the
   command through — a fail-closed design decision security readers
   specifically look for, with the enforcement code to back it up
   (`#48`, agent governance phase 1b).

## 2026-12-21

**Repo:** rajab2030/rmt-platform
**Description:** A free "ask me first" layer for AI agents: risky actions wait for your yes, and every action leaves a record you can check. 2-minute local demo.
**Last push:** 2026-12-20T01:43:01Z

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 3 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-12-07 through 2026-12-20 — `gh api`
was reachable this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 2 (1 unique visitor) |
| Clones | 308 (124 unique cloners) |
| Top referrers | none recorded |
| Top popular paths | `/rajab2030/rmt-platform` ("Overview") — 1 view / 1 unique; `/rajab2030/rmt-platform/issues` ("/issues") — 1 view / 1 unique |

**Deltas vs. prior entry (2026-12-14):**

- Stars: 0 → 0 (no change, sixteen consecutive tracked weeks now)
- Forks: 2 → 3 (+1) — the first new fork since 2026-09-20 (three months with
  no change). `gh api repos/rajab2030/rmt-platform/forks` identifies it as
  `KristofersJurevics`, created 2026-12-19. No way to tell intent from the
  API alone (genuine interest vs. mirror/bot), but it lands the same week as
  the first non-zero view count in a month, which is at least consistent
  with a real visitor rather than only crawler/CI traffic.
- Views (trailing 14d): 0 (0 unique) → 2 (1 unique) — first non-zero view
  week after three zero-view weeks in the last four entries.
- Clones (trailing 14d): 294 (125 unique) → 308 (124 unique) — a small
  increase (+14 total, ~+5%), unique cloners essentially flat (-1). No
  referrer evidence behind it, same as every prior week — still reads as
  CI/bot/mirror traffic rather than a real change in interest.
- Popular paths: last week recorded none; this week shows two, each at a
  single view — the repo Overview and, notably, the **Issues tab**, which
  this log has not seen appear in popular paths before. Too little volume
  to draw a conclusion, but it's the kind of path a prospective user or
  contributor checks before trying something, not a crawler pattern.

Repo-side, the week's real work was reliability hardening on the
self-governing coding-agent guard highlighted in the last two entries: PR
#54 (`08e06b9`, "stop rules matching text the shell never executes") adds
`app/coding_agent/inert_text.py`, which masks text a shell command never
actually executes — comments, data heredocs piped to `cat`/`tee`/`git
commit`/`gh`, `python -` heredocs that call no process or dynamic-code API,
quoted strings passed to `echo`/`printf`/`grep`/`jq`/plain `sed`, and commit
messages — before the risk rules try to match it, so a `sudo`-looking string
sitting inertly inside a heredoc no longer trips a false positive. Masking
is deliberately all-or-nothing per command: anything outside a small
allowlist, a write to a location that actually gets executed (rc files,
`*.sh`, git hooks, systemd, cron, sudoers), a risky env assignment, or
anything the classifier can't parse is left matched exactly as before, so
the fix narrows false positives without opening a bypass. Replayed against
the 70 stored command holds: 7 false positives cleared, zero real matches
lost. PR #55 (`ead4131`) fixed the companion failure mode that let a push
through undecided on 2026-12-11 — one stalled `GET
/coding-agent/holds/{id}` poll past its 5s timeout had been treated as "hold
gone" and let the command through; the hook now tolerates poll failures for
a configurable window (`RMT_CODING_AGENT_POLL_UNREACHABLE_S`, default 30s)
and a single good poll resets it. Both are deployed: the owner restarted the
service at 21:19 UTC on 2026-12-20 on `master`, so a heredoc containing
`sudo` text now passes the fail-closed rule in production, not just in
tests. All above-Core, no `app/core` change. A spot check of README-
referenced links (badges, `README.ar.md`, `GETTING_STARTED.md`,
`quickstart/README.md`, the demo assets, and the dozen `docs/RMT_*`/
`docs/operations/*` links in the README's reference section) found every
target present, and repo topics are unchanged and complete — no hygiene fix
was made this run.

**Suggested next actions (outside GitHub):**

1. **Write up the inert-text false-positive fix (#54) for r/programming**
   (https://www.reddit.com/r/programming/submit) — not yet pitched to this
   log's any prior week (distinct from r/netsec, r/devops, r/sysadmin,
   r/homelab, r/selfhosted, r/LocalLLaMA already used). The story is general-
   interest engineering, not security-niche: "how do you narrow false
   positives in a pattern-matching guard without weakening it" — the
   all-or-nothing masking design and the 7-cleared/0-lost replay result
   against 70 real stored holds is a concrete, verifiable number to lead
   with, and the companion fail-safe fix (#55, don't let a timed-out poll
   silently approve a push) rounds out the "we found a real gap and closed
   it both ways" narrative.
2. **Submit the repo to Hacker Newsletter** (https://hackernewsletter.com/,
   via its submission link) — a curated weekly digest with a broader,
   less security/devops-specific readership than every outlet suggested so
   far (Reddit, Show HN, Lobsters, Changelog News, Console.dev, DevOps
   Weekly, Self-Hosted Weekly, IndieHackers). Worth trying now specifically
   because this week produced the first fork in three months alongside the
   first non-zero view count in a month — a small but real signal that a
   wider, less specialist pass at the README is worth another attempt this
   month.

## 2026-12-28

**Repo:** rajab2030/rmt-platform
**Description:** A free "ask me first" layer for AI agents: risky actions wait for your yes, and every action leaves a record you can check. 2-minute local demo.

| Metric | Value |
|---|---|
| Stars | 0 |
| Forks | 3 |
| Topics | agent-governance, ai-agents, ai-governance, audit-trail, control-plane, devops-automation, homelab, llm-agents, policy-engine, risk-management (all 10 expected topics present) |

Traffic data (trailing 14-day window, 2026-12-14 through 2026-12-27 — `gh api`
was reachable this run):

| Metric (trailing 14 days) | Value |
|---|---|
| Views | 4 (1 unique visitor) |
| Clones | 235 (108 unique cloners) |
| Top referrers | github.com — 1 view, 1 unique |
| Top popular paths | `/rajab2030/rmt-platform` ("Overview") — 2 views, 1 unique; `/rajab2030/rmt-platform/issues` ("/issues") — 2 views, 1 unique |

**Deltas vs. prior entry (2026-12-21):**

- Stars: 0 → 0 (no change, seventeen consecutive tracked weeks now)
- Forks: 3 → 3 (no change — last week's new fork hasn't been followed by
  another yet)
- Views (trailing 14d): 2 (1 unique) → 4 (1 unique) — total views up, but
  still just one distinct visitor across the whole window, same as last
  week.
- Clones (trailing 14d): 308 (124 unique) → 235 (108 unique) — down roughly
  24% on total clones and 13% on unique cloners, after two straight weeks
  above 290. No referrer evidence behind the bulk of the volume, consistent
  with the CI/bot/mirror explanation flagged repeatedly since 2026-10-12.
- Popular paths: the exact same two paths as last entry — repo Overview and
  the Issues tab — for the second consecutive week, each still at a single
  unique visitor. Too little volume to call a trend, but it's the same
  specific visitor pattern (checking the repo and its issues, not just
  landing on the front page) seen last week.

Repo-side, two PRs landed since the last entry, both above-Core: **#60**
(`bb08efb`, 2026-12-25) adds a second worked example of the governed
lifecycle — `tools/rmt-showcase-agent/rmt_release_tagger.py`, a standalone
stdlib-only client that creates a git release tag through the full
grant → preview → propose → hold → approve → verify path (approval requires
typing the tag name back, no auto-approve, exits 0 only on
`verified_success`), plus a new walkthrough section in `GETTING_STARTED.md`.
This is the first time the repo demonstrates the governance pattern applied
to a domain other than the original showcase action. **#59** (`9a56c37`,
2026-12-25) is a security-hardening pass fixing four high-priority findings
in the agent gateway itself: agent tokens are now propose-only with durable
separation of duties, grant claims are atomic and single-use, grants are
domain-scoped, and reads of a caller-chosen git repository go through new
safe-path checks (`app/coding_agent/safe_git.py`) rather than trusting
caller-supplied paths directly; the release tagger was also updated to name
the git domain when it requests a grant. Both are documented in
`docs/RMT_SECURITY_REMEDIATION.md` and reflected in updated
`RMT_GUARANTEES.md`/`RMT_THREAT_MODEL.md` sections. No `app/core` change in
either PR. A spot check of README-referenced links (the MIT license badge,
`README.ar.md`, `GETTING_STARTED.md`, the demo walkthrough doc,
`docs/operations/AGENT_API.md`, `RMT_GUARANTEES.md`, `RMT_THREAT_MODEL.md`,
and the new `rmt_release_tagger.py`) found everything present, and repo
topics are unchanged and complete — no hygiene fix was made this run.

**Suggested next actions (outside GitHub):**

1. **Submit the gateway-hardening findings (#59) to the tl;dr sec newsletter**
   (https://tldrsec.com — via its "suggest a link" submission form) — a
   security-engineer-focused curated newsletter not yet tried in any prior
   week (distinct from r/netsec, Hacker Newsletter, DevOps Weekly, and
   Changelog News already suggested). The concrete hook: four specific,
   nameable findings fixed in one pass — propose-only agent tokens with
   durable separation of duties, atomic single-use grant claims,
   domain-scoped grants, and safe reads of a caller-chosen git repository —
   each with real enforcement code (`app/coding_agent/safe_git.py`,
   `app/agent/authority.py`) to back it up, which is exactly the kind of
   concrete fix tl;dr sec's readership looks for over a generic security
   claim.
2. **Post the release-tagger (#60) to r/softwarearchitecture**
   (https://www.reddit.com/r/softwarearchitecture/submit) — a venue this
   log hasn't tried, and a better fit for this week's story than any
   security- or homelab-focused subreddit already used: the hook isn't a
   new feature so much as proof the frozen-Core/domain split actually holds
   up in practice — a second domain (git-tag releases) was built entirely
   above Core and reuses the exact same grant → preview → propose → hold →
   approve → verify path as the original showcase action, with zero changes
   to `app/core`. Frame it as "what it looks like when your core lifecycle
   is boring enough that a second use case just plugs into it."
