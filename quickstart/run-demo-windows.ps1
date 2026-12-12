<#
RMT quickstart for Windows, without Docker.

Runs the same local, disposable demo as `docker compose run --rm showcase`,
straight from PowerShell. From the repository folder:

    powershell -ExecutionPolicy Bypass -File quickstart\run-demo-windows.ps1

What it does:
  1. Checks for Python 3.12 or newer and Git. It does not install them.
  2. Creates a Python environment in .rmt-demo\venv inside this repository
     folder (only the first time) and installs the backend's pinned packages
     there, with pip's download cache turned off.
  3. Makes a throwaway Git repository and evidence files in
     .rmt-demo\run-<id>, also inside this folder.
  4. Starts RMT on 127.0.0.1 only, with demo settings (agent on, auth off).
  5. Runs the five-act walkthrough, then stops RMT and deletes the run
     folder.

It needs no Docker, WSL, Hyper-V or other Windows feature, and it changes no
system setting, PATH, service or registry entry. The demo settings are set
only for this PowerShell window and removed at the end. To remove everything,
delete the .rmt-demo folder (or the whole repository folder).

Demo settings only: authentication is off. Never reuse them outside a local
demo. See quickstart/README.md for the limits of this demo.

Options:
  -Port 18800    use another port if 18765 is taken
  -Reinstall     rebuild the Python environment from scratch
  -KeepFiles     keep the temporary folder (evidence and server log)
#>
[CmdletBinding()]
param(
    [int]$Port = 18765,
    [switch]$Reinstall,
    [switch]$KeepFiles
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2

$MinMajor = 3
$MinMinor = 12

function Say([string]$Text) { Write-Host $Text }
function Fail([string]$Text) {
    Write-Host ""
    Write-Host "Stopped: $Text" -ForegroundColor Red
    exit 1
}

# --- Find the repository --------------------------------------------------
$RepoRoot   = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $RepoRoot 'projects\homelab-control-center\backend'
$Showcase   = Join-Path $RepoRoot 'tools\rmt-showcase-agent\rmt_showcase.py'
$LockFile   = Join-Path $BackendDir 'requirements.lock.txt'
foreach ($p in @($BackendDir, $Showcase, $LockFile)) {
    if (-not (Test-Path -LiteralPath $p)) {
        Fail "can't find $p. Run this script from inside the rmt-platform folder you cloned."
    }
}

# --- Check Git -------------------------------------------------------------
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Fail "Git isn't installed or isn't on PATH. Install it from https://git-scm.com/download/win, then open a new PowerShell window."
}

# --- Find Python 3.12+ -----------------------------------------------------
# Tries the py launcher first, then python. The Microsoft Store placeholder
# 'python' prints nothing useful, so each candidate is asked for its version.
function Test-Python([string]$Exe, [string[]]$PreArgs) {
    if (-not (Get-Command $Exe -ErrorAction SilentlyContinue)) { return $null }
    try {
        $out = & $Exe @PreArgs -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
    } catch { return $null }
    if ($LASTEXITCODE -ne 0 -or -not $out) { return $null }
    $parts = ([string]$out).Trim().Split('.')
    if ($parts.Count -ne 2) { return $null }
    $maj = [int]$parts[0]; $min = [int]$parts[1]
    if ($maj -gt $MinMajor -or ($maj -eq $MinMajor -and $min -ge $MinMinor)) {
        return [pscustomobject]@{ Exe = $Exe; PreArgs = $PreArgs; Version = "$maj.$min" }
    }
    return $null
}

$Python = $null
foreach ($c in @(
        @{ Exe = 'py';      PreArgs = @('-3') },
        @{ Exe = 'python';  PreArgs = @() },
        @{ Exe = 'python3'; PreArgs = @() })) {
    $Python = Test-Python $c.Exe $c.PreArgs
    if ($Python) { break }
}
if (-not $Python) {
    Fail ("Python $MinMajor.$MinMinor or newer wasn't found, and this script doesn't install it. " +
          "If you choose to install it (https://www.python.org/downloads/windows/), " +
          "open a new PowerShell window afterwards and run this again.")
}
Say "Using Python $($Python.Version) ($($Python.Exe))."

# --- Python environment (created once, reused) -----------------------------
$EnvRoot  = Join-Path $RepoRoot '.rmt-demo'
$VenvDir  = Join-Path $EnvRoot 'venv'
$VenvPy   = Join-Path $VenvDir 'Scripts\python.exe'
$Stamp    = Join-Path $VenvDir 'rmt-lock.sha256'
$LockHash = (Get-FileHash -LiteralPath $LockFile -Algorithm SHA256).Hash

if ($Reinstall -and (Test-Path -LiteralPath $VenvDir)) {
    Say "Removing the old Python environment..."
    Remove-Item -LiteralPath $VenvDir -Recurse -Force
}
if (-not (Test-Path -LiteralPath $VenvPy)) {
    Say "Creating a Python environment in $VenvDir (first run only)..."
    New-Item -ItemType Directory -Force -Path $EnvRoot | Out-Null
    & $Python.Exe @($Python.PreArgs) -m venv $VenvDir
    if ($LASTEXITCODE -ne 0) { Fail "Python couldn't create the environment in $VenvDir." }
}

$Installed = $false
if (Test-Path -LiteralPath $Stamp) {
    $Installed = ((Get-Content -LiteralPath $Stamp -Raw).Trim() -eq $LockHash)
}
if (-not $Installed) {
    Say "Installing RMT's Python packages (first run only, needs internet)..."
    # uvloop doesn't run on Windows; uvicorn works without it.
    $WinReq = Join-Path $EnvRoot 'requirements-windows.txt'
    Get-Content -LiteralPath $LockFile |
        Where-Object { $_ -notmatch '^\s*uvloop\s*==' } |
        Set-Content -LiteralPath $WinReq -Encoding ASCII
    & $VenvPy -m pip install --disable-pip-version-check --no-cache-dir -q -r $WinReq
    if ($LASTEXITCODE -ne 0) {
        Fail "installing the packages failed (see the messages above). Check your internet connection and try again with -Reinstall."
    }
    Set-Content -LiteralPath $Stamp -Value $LockHash -Encoding ASCII
}

# --- Is the port free? -----------------------------------------------------
& $VenvPy -c "import socket,sys; s=socket.socket(); s.settimeout(1); sys.exit(0 if s.connect_ex(('127.0.0.1', $Port)) else 1)"
if ($LASTEXITCODE -ne 0) {
    Fail "something is already using port $Port. Run this script again with another port, for example -Port 18800."
}

# --- Throwaway workspace ---------------------------------------------------
$Work     = Join-Path $EnvRoot ("run-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
$DemoRepo = Join-Path $Work 'demo-repo'
New-Item -ItemType Directory -Force -Path $DemoRepo | Out-Null

& git init -q $DemoRepo
if ($LASTEXITCODE -ne 0) { Fail "git couldn't create the demo repository." }
Set-Content -LiteralPath (Join-Path $DemoRepo 'README') -Value 'disposable repository for the RMT quickstart' -Encoding ASCII
& git -C $DemoRepo add README
& git -C $DemoRepo -c 'user.email=demo@example.com' -c 'user.name=RMT Demo' -c 'commit.gpgsign=false' commit -q -m init
if ($LASTEXITCODE -ne 0) { Fail "git couldn't make the first commit in the demo repository." }

# --- Demo settings (this PowerShell window and its children only) ----------
$env:RMT_AUTH_ENABLED         = 'false'
$env:RMT_AGENT_ENABLED        = 'true'
$env:RMT_CODING_AGENT_ENABLED = 'false'
$env:RMT_AGENT_GIT_REPO_PATH  = $DemoRepo
$env:RMT_EVIDENCE_DB          = Join-Path $Work 'governance_evidence.db'
$env:RMT_REASONING_DB         = Join-Path $Work 'reasoning.db'
$env:RMT_BUDGET_DB            = Join-Path $Work 'budget.db'
$env:PYTHONUTF8               = '1'
$env:PYTHONDONTWRITEBYTECODE  = '1'

$ServerOut = Join-Path $Work 'rmt-server.log'
$ServerErr = Join-Path $Work 'rmt-server-errors.log'
$Server = $null

try {
    Say "Starting RMT on http://127.0.0.1:$Port ..."
    $Server = Start-Process -FilePath $VenvPy `
        -ArgumentList @('-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', "$Port") `
        -WorkingDirectory $BackendDir -NoNewWindow -PassThru `
        -RedirectStandardOutput $ServerOut -RedirectStandardError $ServerErr

    $ready = $false
    for ($i = 0; $i -lt 60; $i++) {
        if ($Server.HasExited) { break }
        # uvicorn opens the port only after RMT has finished starting up.
        # The check answers by exit code alone and prints nothing, because in
        # Windows PowerShell stderr output from a native command can stop the
        # script.
        & $VenvPy -c "import socket,sys; s=socket.socket(); s.settimeout(2); sys.exit(0 if s.connect_ex(('127.0.0.1', $Port)) == 0 else 1)"
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ready) {
        $KeepFiles = $true
        Say ""
        Say "Last lines of the RMT log:"
        if (Test-Path -LiteralPath $ServerErr) { Get-Content -LiteralPath $ServerErr -Tail 20 | ForEach-Object { Say "  $_" } }
        Fail "RMT didn't start within 30 seconds. The full log is in $Work"
    }

    $env:RMT_URL   = "http://127.0.0.1:$Port"
    # Any non-empty value works while auth is off; actions are recorded as
    # the local-dev operator.
    $env:RMT_TOKEN = 'local-dev'

    Say "RMT is running. Starting the walkthrough. Press Enter when it asks you to approve."
    & $VenvPy $Showcase
    $ShowcaseExit = $LASTEXITCODE
    if ($ShowcaseExit -ne 0) {
        $KeepFiles = $true
        Say ""
        Write-Host "The walkthrough stopped with an error (exit code $ShowcaseExit). The RMT log is in $Work" -ForegroundColor Yellow
    }
}
finally {
    if ($Server -and -not $Server.HasExited) {
        Say ""
        Say "Stopping RMT..."
        Stop-Process -Id $Server.Id -Force -ErrorAction SilentlyContinue
        $Server.WaitForExit(5000) | Out-Null
    }
    foreach ($name in @('RMT_AUTH_ENABLED', 'RMT_AGENT_ENABLED', 'RMT_CODING_AGENT_ENABLED',
                        'RMT_AGENT_GIT_REPO_PATH', 'RMT_EVIDENCE_DB', 'RMT_REASONING_DB',
                        'RMT_BUDGET_DB', 'RMT_URL', 'RMT_TOKEN', 'PYTHONUTF8',
                        'PYTHONDONTWRITEBYTECODE')) {
        Remove-Item -Path "Env:$name" -ErrorAction SilentlyContinue
    }
    if ($KeepFiles) {
        Say "Kept the demo files in $Work"
    } elseif (Test-Path -LiteralPath $Work) {
        Remove-Item -LiteralPath $Work -Recurse -Force -ErrorAction SilentlyContinue
        Say "Deleted this run's demo files. The Python environment stays in $VenvDir for next time."
    }
}
