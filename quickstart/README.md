# RMT quickstart

Run the Agent Governance Gateway walkthrough locally with one command. You
don't need Python, an LLM, secrets, or any configuration.

```bash
git clone https://github.com/rajab2030/rmt-platform.git
cd rmt-platform
docker compose run --rm showcase
```

When the walkthrough holds an action for approval, press **Enter** to approve
it as the operator. When you're done:

```bash
docker compose down
```

## What it does

`compose.yaml` builds one image from `quickstart/Dockerfile` and starts two
containers:

- **`rmt`**: the RMT backend, with the agent gateway on and authentication
  off. A disposable Git repository is created inside the image; the demo
  creates and removes tags there. The API is published on `127.0.0.1:8000`
  only.
- **`showcase`**: `tools/rmt-showcase-agent/rmt_showcase.py`, which walks an
  agent through five acts: a scoped grant, a preview, a proposal, a refused
  attempt to reuse the grant, and a separately granted removal. Every line of
  output is a real response from the `rmt` container.

The first run spends most of its time building the image. Later runs start in
a few seconds. `docker compose up` on its own starts only the backend.

## Limits of this demo

Read these before drawing conclusions from the walkthrough:

- **Trusted operator.** RMT is built for trusted-operator environments. It's
  not a defence against someone who already controls the host.
- **One credential.** Authentication is off, so every call is recorded as the
  `local-dev` operator: the same identity grants, proposes and approves. This
  doesn't demonstrate independent approver identities or separation of duties.
- **Only what goes through the gateway is governed.** Anything done directly
  on the host, or in the container, is outside RMT's boundary.
- **Disposable state.** Evidence is stored inside the `rmt` container and is
  deleted by `docker compose down`.
- **No Docker domain.** The Docker socket isn't mounted, so the homelab domain
  runs in simulation mode. Its collector errors in the `rmt` logs are expected.
- Approval depends on policy, so not every action needs a human. An absent
  verification result is not a verified success.

Full detail: [guarantees and limits](../docs/RMT_GUARANTEES.md) and the
[threat model](../docs/RMT_THREAT_MODEL.md). Never expose this port or reuse
these settings outside a local demo.

## Requirements

- Docker with Compose v2 (`docker compose version`).
- **On Windows:** you can skip Docker entirely. See
  [Windows without Docker](#windows-without-docker) below. To use Docker
  instead, pick one of these two ways.

  **With Docker Desktop:**
  1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/)
     and keep the WSL 2 option on during setup. If it asks you to restart,
     restart.
  2. Open Docker Desktop and wait until it says the engine is running.
  3. Open a **new** PowerShell window and check that Docker is found:
     `docker --version` and then `docker compose version`. Both should print
     a version number.
  4. Run the commands above from that window.

  **Without Docker Desktop (free Docker Engine inside Ubuntu):**
  1. In PowerShell, install Ubuntu for WSL, then restart if asked:
     `wsl --install -d Ubuntu`. Open **Ubuntu** from the Start menu and
     create a Linux user name and password when it asks.
  2. In the Ubuntu window, install Docker Engine with Docker's own script,
     and let your user run it:
     ```bash
     curl -fsSL https://get.docker.com | sudo sh
     sudo usermod -aG docker $USER
     ```
     The script says that Docker Desktop is recommended for WSL and waits 20
     seconds. Let it carry on.
  3. Close the Ubuntu window and open it again, so the new permission
     applies. Check with `docker --version` and `docker compose version`.
     If Docker says it can't connect, start it with
     `sudo service docker start`.
  4. Run the commands above **in the Ubuntu window**, not in PowerShell.

  The same steps 2 to 4 work on any Ubuntu machine or virtual machine.
- Network access to Docker Hub, the Debian package mirrors and PyPI for the
  first build.

Tested on Linux (Docker 29, Compose 5). The Windows script below has been
run end to end on Windows PowerShell 5.1 with Python 3.12. The Docker routes
on Windows haven't been verified yet; if you try one, a
[setup report](https://github.com/rajab2030/rmt-platform/discussions) helps.

## Windows without Docker

`quickstart/run-demo-windows.ps1` runs the same walkthrough straight from
PowerShell. It needs only Python 3.12 or newer and Git, and it doesn't
install either of them.

```powershell
git clone https://github.com/rajab2030/rmt-platform.git
cd rmt-platform
powershell -ExecutionPolicy Bypass -File quickstart\run-demo-windows.ps1
```

`-ExecutionPolicy Bypass` applies to that one command only; it doesn't change
your system's setting. Press **Enter** when the walkthrough asks you to
approve.

What it puts on your computer, all inside the `rmt-platform` folder:

- `.rmt-demo\venv`: a Python environment with the backend's pinned packages
  (about the same list as `requirements.lock.txt`, minus `uvloop`, which
  doesn't run on Windows). Made on the first run and reused after that.
- `.rmt-demo\run-<id>`: a throwaway Git repository, the evidence database
  and the server log for one run. Deleted when the run ends, unless you pass
  `-KeepFiles`.

It doesn't use or turn on Docker, WSL, Hyper-V or any other Windows feature,
and it doesn't change PATH, services or system settings. RMT listens on
`127.0.0.1:18765` only. If that port is taken, add `-Port 18800` (or any free
port). To remove everything, delete the `.rmt-demo` folder.

## Troubleshooting

- **`docker : The term 'docker' is not recognized`** (Windows PowerShell).
  Docker isn't installed, or this window was opened before it was. The
  quickest fix is to skip Docker and use
  [Windows without Docker](#windows-without-docker). Otherwise follow one of
  the Docker ways under Requirements, then check with `docker --version`.
- **Port 8000 is already in use.** Pick another host port:
  `RMT_QUICKSTART_PORT=8099 docker compose run --rm showcase`. On PowerShell,
  set `$env:RMT_QUICKSTART_PORT = "8099"` first.
- **`error: No interactive approval received; leaving the action held.`**
  The showcase needs an interactive terminal to read your Enter. Run it
  directly in a terminal, not through a pipe or a CI job.
- **Rebuild after changing the code:** `docker compose build`.
- **Logs:** `docker compose logs rmt`.

To run the backend without Docker, see
[the showcase README](../tools/rmt-showcase-agent/README.md).
