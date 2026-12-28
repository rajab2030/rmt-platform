# RMT — run your applications from one place

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/brand/rmt-logo.svg"><img src="docs/assets/brand/rmt-logo-light.svg" alt="RMT — Run, Monitor, Track" width="640"></picture></p>

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**English** · [العربية](README.ar.md)

**RMT (Run, Monitor, Track) is a free, open-source platform for running and managing different
applications from one place, whatever they run on.** It starts and stops them,
shows whether they really work, and keeps a record of what was done. Docker is
one way to run an application, not a requirement.

## Run your applications

On Pop!_OS or Ubuntu, with Python 3.12 or newer:

```bash
git clone https://github.com/rajab2030/rmt-platform.git
cd rmt-platform
tools/apps/rmt-apps.sh
```

Open <http://127.0.0.1:18800/apps/ui>. No Docker, no administrator rights,
no accounts. [Add your applications](tools/apps/README.md).

This part is new: it manages applications you have already installed as user
services on the same computer. It doesn't install or update them yet.

## Also included: "ask me first" for AI agents

You let an AI agent (a coding agent like Claude Code, or your own script)
run commands on your machine, your repo or your homelab. Most of what it does
is harmless. A few things are not: a force-push, a hard reset, deleting a
folder, deleting a release tag, restarting a service.

RMT sits between the agent and those actions:

| Without RMT | With RMT |
|---|---|
| The agent runs the risky command, and you find out later. | The command waits. You see what it wants to do and why it's risky, then say yes or no. |
| The agent's permission covers everything it can reach. | Permission covers one action on one target, can be used once, and expires. |
| "Did that actually work?" is a guess. | RMT checks the result afterwards. "Couldn't check" is shown as that, never as success. |
| No trail of who allowed what. | Every request, decision, approval and result is saved and linked, and can be exported. |

### Try the agent demo in 2 minutes

You need [Git](https://git-scm.com/downloads) and
[Docker](https://www.docker.com/products/docker-desktop/) (with Compose v2).
No Python, no AI model, no accounts or keys. On Windows you can skip
Docker: `powershell -ExecutionPolicy Bypass -File quickstart\run-demo-windows.ps1`
needs only Python 3.12+ and Git. See
[Windows without Docker](quickstart/README.md#windows-without-docker). Everything runs on your own
computer, and nothing outside it is touched.

```bash
git clone https://github.com/rajab2030/rmt-platform.git
cd rmt-platform
docker compose run --rm showcase
```

An example agent asks to create and then delete a Git tag in a throwaway
repository. When RMT holds a request, press **Enter** to approve it: you are
the person in charge. When you're done, `docker compose down` stops
everything and deletes the demo's records.

![Recorded local walkthrough: a scoped permission, a preview, a held request, a refused reuse, and approved actions with their checked results](docs/assets/agent-governance-demo.gif)

*Excerpts from a recorded local run; the approvals were automated for the
recording.* [Transcript and setup](docs/assets/agent-governance-demo.md).

No Docker? Use the [step-by-step guide](GETTING_STARTED.md) (Python 3.12).
Trouble? See the [quickstart troubleshooting](quickstart/README.md#troubleshooting).

### Use it with Claude Code

A small hook makes Claude Code ask RMT before each shell command. Commands that
match a short list of risky patterns (force-push, hard reset, recursive
delete, `git clean -f`, `sudo`, service restarts) wait for your decision.
Everything else runs straight away.

[Set it up in your own project](tools/claude-code-guard/README.md).

It's a safety net for an agent that cooperates, not a lock: if RMT isn't
reachable, the command runs with a warning, and only the listed patterns are
held.

## What RMT doesn't promise

Read this before you rely on it:

- **It only sees what goes through it.** Anything done directly on the
  machine, or by a tool that doesn't call RMT, is outside it.
- **It assumes you trust the people running it.** It's not a defence against
  someone who already controls the computer.
- **Not every action needs a person.** Your rules decide which actions are held.
- **The quick demo uses one identity**, so you approve your own agent's
  requests. In real use, different people can hold those roles.
- **It's built for occasional, important actions** (releases, deletions,
  restarts, payments), not thousands of actions a second.

Full detail: [guarantees and limits](docs/RMT_GUARANTEES.md) ·
[threat model](docs/RMT_THREAT_MODEL.md).

## Help shape it

RMT is early and has few users so far. The most useful thing you can do is try
the 2-minute demo and tell us where you got stuck:

- [Share feedback or a setup report](https://github.com/rajab2030/rmt-platform/discussions)
- [Pick a starter issue](https://github.com/rajab2030/rmt-platform/contribute)
- [Contributing guide](CONTRIBUTING.md) · [Security policy](SECURITY.md)

## For the curious: how it works inside

Every action goes through the same seven steps:
**Understand → Decide → Govern → Authorize → Execute → Verify → Learn.**
That shared core is fixed and tested; new uses (Git, Docker in a homelab,
coding agents) are added as modules around it, without changing it.

- [Agent API](docs/operations/AGENT_API.md): connect your own agent
- [What RMT is and isn't](docs/RMT_MASTER_DEFINITION.md)
- [Capabilities and their evidence](docs/RMT_CAPABILITIES_EVIDENCE.md)
- [Metrics](docs/operations/METRICS.md) ·
  [Improvement roadmap](docs/RMT_IMPROVEMENT_ROADMAP.md)
- [Project status](RMT_CONTEXT.md) ·
  [Rules for AI coding agents working on this repo](AGENTS.md)

RMT was first built and tested on its author's own homelab (Portainer,
Uptime Kuma and Dozzle on Ubuntu with Docker), where restarts and health
checks still go through it.

## License

[MIT](LICENSE): free to use, change and share.
