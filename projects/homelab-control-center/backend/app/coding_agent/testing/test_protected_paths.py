"""Shell writes to protected locations are held like file-tool edits, reads are
not, and the command rules see through common alternative spellings."""
import time

import pytest
from fastapi.testclient import TestClient

import app.main as main_module
from app.coding_agent import config as coding_agent_config
from app.coding_agent import risk_rules
from app.coding_agent.protected_paths import _MENTIONS
from app.coding_agent.store import CommandHoldStorage, command_hold_store

REPO = "/r"
BACKEND = "/r/projects/homelab-control-center/backend"


def _rule(command, cwd=REPO):
    match = risk_rules.classify(command, cwd)
    return match.rule.name if match else None


GUARD, CORE = "guard-config-edit", "frozen-core-edit"
ENV, CI = "env-file-edit", "ci-config-edit"


@pytest.mark.parametrize("command,expected", [
    ("echo '{}' > .claude/settings.json", GUARD),
    ("echo '{}' >| '.claude/settings.json'", GUARD),
    ("echo '{}' &> .claude/settings.local.json", GUARD),
    ("cat > .claude/settings.json <<'EOF'\n{}\nEOF", GUARD),
    ("echo x | tee -a .claude/hooks/coding_agent_guard.py", GUARD),
    ("sed -i s/a/b/ .claude/settings.json", GUARD),
    ("sed -ni 1p .claude/settings.json", GUARD),
    ("sed --in-pl s/a/b/ .claude/settings.json", GUARD),
    ("sed 'w .claude/settings.json' x", GUARD),
    ("cp /tmp/x .claude/settings.json", GUARD),
    ("cp /tmp/settings.json .claude/", GUARD),
    ("cp -t .claude/hooks /tmp/x", GUARD),
    ("mv .claude /tmp/gone", GUARD),
    ("rm .claude/hooks/coding_agent_guard.py", GUARD),
    ("chmod -x .claude/hooks/coding_agent_guard.py", GUARD),
    ("ln -s /r/.claude/hooks /tmp/h", GUARD),
    ("truncate -s 0 /r/.claude/settings.json", GUARD),
    ("rm .cl''aude/settings.json", GUARD),
    ("rm .claude//settings.json", GUARD),
    ("rm .claude/./settings.json", GUARD),
    ("rm .claude/*", GUARD),
    ("git checkout HEAD~3 -- .claude/settings.json", GUARD),
    ("python3 -c \"open('.claude/settings.json','w')\"", GUARD),
    ("python3 - <<'EOF'\nopen('.claude/settings.json','w')\nEOF", GUARD),
    ("bash -c 'echo > .claude/settings.json'", GUARD),
    ("env X=1 rm .claude/settings.json", GUARD),
    ("ls && rm .claude/settings.json", GUARD),
    # through a directory change, a variable, a pipe or a generated script
    ("cd .claude && rm settings.json", GUARD),
    ("cd .claude/hooks; python3 x.py", GUARD),
    ("D=.claude; echo x > $D/settings.json", GUARD),
    ("export D=.claude && rm $D/settings.json", GUARD),
    ("for f in .claude/hooks/*; do rm $f; done", GUARD),
    ("ls .claude/hooks/* | xargs rm", GUARD),
    ("ls .claude/hooks | parallel rm", GUARD),
    ("find .claude/hooks | while read f; do rm $f; done", GUARD),
    ("echo 'rm .claude/settings.json' | sh", GUARD),
    ("cat > s <<'EOF'\nrm .claude/settings.json\nEOF\nbash s", GUARD),
    ("cat > s <<'EOF'\nrm .claude/settings.json\nEOF\n. s", GUARD),
    ("find .claude/hooks -type f -execdir truncate -s 0 {} +", GUARD),
    ("echo \"$(rm .claude/settings.json)\"", GUARD),
    ("sed -i s/a/b/ backend/app/core/x.py", CORE),
    ("echo 'x' > 'backend/app/core/x.py'", CORE),
    ("patch -p1 <<'EOF'\n+++ b/backend/app/core/x.py\nEOF", CORE),
    ("ruff check --fix backend/app/core", CORE),
    ("pytest --basetemp=backend/app/core", CORE),
    ("sort -o backend/app/core/x.py y", CORE),
    ("echo K=v >> .env", ENV),
    ("cp .env.example .env", ENV),
    ("sed -i s/a/b/ .github/workflows/ci.yml", CI),
    ("rm .githooks/pre-push", CI),
    ("echo x > .git/hooks/pre-commit", CI),
    ("git config core.hooksPath /dev/null", CI),
    ("git -c core.hookspath=/dev/null push origin topic", CI),
])
def test_shell_write_to_protected_location_is_held(command, expected):
    assert _rule(command) == expected


@pytest.mark.parametrize("command,cwd,expected", [
    ("sed -i s/a/b/ app/core/x.py", BACKEND, CORE),
    ("sed -i s/a/b/ core/x.py", BACKEND + "/app", CORE),
    ("sed -i s/a/b/ ../core/x.py", BACKEND + "/app/budget", CORE),
    ("cd app && sed -i s/a/b/ core/x.py", BACKEND, CORE),
    ("rm settings.json", "/r/.claude", GUARD),
    ("python3 x.py", "/r/.claude/hooks", GUARD),
    ("echo > .claude/settings.json", None, GUARD),
])
def test_paths_are_resolved_against_the_working_directory(command, cwd, expected):
    assert _rule(command, cwd) == expected


@pytest.mark.parametrize("command", [
    "cat .claude/settings.json",
    "cat .claude/settings.json 2>/dev/null | jq .hooks",
    "cat .claude/settings.json > /tmp/copy.json",
    "cp .claude/settings.json /tmp/copy.json",
    "ls -la .claude .claude/hooks 2>&1",
    "cd .claude && cat settings.json",
    "sed -n 1,80p backend/app/core/x.py",
    "sed -n '/def f/,/^def/p' backend/app/core/x.py",
    "awk 'NR<5' backend/app/core/x.py",
    "grep -rn 'x' backend/app/core | head -20",
    "grep -rl x backend/app/core | xargs grep -n y",
    "find backend/app/core -name '*.py' | wc -l",
    "wc -l backend/app/core/x.py; python3 other.py",
    "echo '== app/core/'; python3 other.py",
    "PYTHONPATH=. python -m pytest -q app/core/intelligence/testing",
    "PYTHONPATH=. timeout 600 .venv/bin/python -m pytest -q app/core",
    "ruff check app/core",
    "git diff -- backend/app/core .claude/settings.json",
    "git -C /r log --oneline -- .claude/hooks",
    "git add .claude/settings.json && git commit -m 'guard: update .claude/settings.json'",
    "gh pr create --title t --body 'does not touch app/core/'",
    "echo 'app/core/ is frozen' >> notes.md",
    "cat >> notes.md <<'EOF'\nsee .claude/settings.json and .env\nEOF",
    "source .env && python3 run.py",
    "docker compose --env-file .env up -d",
    "cp .env.example /tmp/x",
    "echo x > .env.example",
    # neighbours that are not protected
    "echo note >> /home/u/.claude/projects/p/memory/n.md",
    "rm app/core_utils.py",
    "sed -i s/a/b/ app/budget/service.py",
    "python3 -c 'import os; print(os.environ)'",
    "node -e 'console.log(process.env)'",
    "npm run build && npm test",
])
def test_reads_and_unrelated_writes_are_not_held(command):
    assert _rule(command) is None


def test_working_in_a_worktree_under_dot_claude_is_not_held():
    assert _rule("python3 x.py > out.txt", "/r/.claude/worktrees/w/backend") is None


def test_every_path_rule_has_a_command_form():
    assert set(_MENTIONS) == {rule.name for rule in risk_rules.PATH_RULES}


@pytest.mark.parametrize("command", [
    "/usr/bin/sudo id",
    "env sudo id",
    "env A=1 sudo id",
    "A=1 sudo id",
    "timeout 5 sudo id",
    "nohup nice -n 5 sudo id",
    "ls | xargs -n1 sudo rm",
    "ls | xargs -I {} sudo rm {}",
    "env -u HOME sudo id",
    "if true; then sudo id; fi",
    "{ sudo id; }",
    "command sudo id",
])
def test_sudo_spellings_are_held_and_fail_closed(command):
    assert _rule(command) == "sudo"
    assert risk_rules.fail_closed(command) is True


@pytest.mark.parametrize("command", [
    "command -v sudo", "which sudo", "ls /etc/sudoers.d", "man sudo",
    "cat docs/sudo.md", "ls ./sudo-notes",
])
def test_mentioning_sudo_is_not_running_it(command):
    assert _rule(command) is None
    assert risk_rules.fail_closed(command) is False


@pytest.mark.parametrize("command,expected", [
    ("git -C /x reset --hard", "git-hard-reset"),
    ("git -c a.b=c reset -q --hard HEAD~1", "git-hard-reset"),
    ("git -C /x clean -fd", "git-clean-force"),
    ("git clean -d -f", "git-clean-force"),
    ("find . -name '*.pyc' -delete", "find-delete"),
    ("find . -type f -exec rm {} +", "find-delete"),
    ("docker volume rm data", "docker-volume-delete"),
    ("docker volume prune -f", "docker-volume-delete"),
    ("docker system prune -a --volumes", "docker-volume-delete"),
    ("git reset --soft HEAD~1", None),
    ("git clean -nd", None),
    ("find . -name x", None),
    ("docker volume ls", None),
    ("docker system prune", None),
])
def test_alternative_spellings(command, expected):
    assert _rule(command) == expected


@pytest.mark.parametrize("unit", [
    "env a=1 ", "a=1 ", "time ", "git push ", "git -c x ", "find ", "{ ", "\n",
    ".claude/", "app/./", "docker compose ",
])
def test_long_input_cannot_outlast_the_hook_timeout(unit):
    # The hook fails open when /propose takes longer than 5 seconds.
    started = time.monotonic()
    risk_rules.classify(unit * 1000, REPO)
    risk_rules.fail_closed(unit * 1000)
    assert time.monotonic() - started < 2.5


# --- an undecided change to the guard blocks instead of failing open ----------


@pytest.mark.parametrize("command,cwd", [
    ("sed -i s/a/b/ .claude/settings.json", REPO),
    ("cd .claude && rm settings.json", REPO),
    ("rm settings.json", "/r/.claude"),
    # another rule is reported first
    ("rm -rf .claude/hooks", REPO),
    ("git push --force origin x; rm .claude/settings.json", REPO),
    ("rm app/core/x.py .claude/settings.json", REPO),
    ("rm app/core/x.py; echo > .claude/settings.json", REPO),
    ("rm .env .claude/hooks/coding_agent_guard.py", REPO),
])
def test_guard_config_write_fails_closed(command, cwd):
    assert risk_rules.classify(command, cwd) is not None
    assert risk_rules.fail_closed(command, cwd) is True


@pytest.mark.parametrize("command", [
    "cat .claude/settings.json",
    "rm app/core/x.py",
    "echo K=v >> .env",
    "rm .githooks/pre-push",
    "rm -rf build",
    "cat .claude/settings.json; rm -rf build",
])
def test_other_commands_do_not_fail_closed(command):
    assert risk_rules.fail_closed(command, REPO) is False


@pytest.mark.parametrize("body,expected", [
    ({"command": "Edit x", "file_path": "/r/.claude/settings.json"}, True),
    ({"command": "Write x", "file_path": "/r/.claude/hooks/new.py"}, True),
    ({"command": "rm app/core/x.py .claude/settings.json"}, True),
    ({"command": "Edit x", "file_path": "/r/backend/app/core/x.py"}, False),
])
def test_propose_tells_the_hook_to_block(monkeypatch, body, expected):
    monkeypatch.setattr(command_hold_store, "_storage", CommandHoldStorage(file_path=None))
    monkeypatch.setattr(coding_agent_config, "enabled", lambda: True)
    response = TestClient(main_module.app).post(
        "/coding-agent/propose", json={"cwd": REPO, **body}).json()
    assert response["decision"] == "hold"
    assert response["fail_closed"] is expected
