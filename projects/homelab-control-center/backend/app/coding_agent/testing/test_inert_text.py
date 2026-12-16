"""Agent governance: rules must not match text the shell never executes
(heredoc data, commit messages, search patterns, comments), and masking must
never hide text that something in the same command could execute."""
import pytest

from app.coding_agent import risk_rules
from app.coding_agent.inert_text import mask_inert_text


def _rule(command):
    match = risk_rules.classify(command)
    return match.rule.name if match else None


# --- false positives that are now let through --------------------------------

INERT = [
    # The 2026-12-15 memory-note false positive.
    "cd /home/x/memory && cat >> status.md <<'EOF'\n\nsudo is still open\nEOF",
    "cat > notes.md <<'EOF'\nrun: sudo systemctl restart x\nrm -rf build\nEOF",
    'cat <<"EOF" > notes.md\nsudo ls\nEOF',
    "tee -a notes.md <<'EOF' >/dev/null\ngit push --force origin master\nEOF",
    "cat <<-'EOF' > notes.md\n\tsudo ls\n\tEOF",
    # unquoted delimiter is fine without a command substitution in the body
    "cat > notes.md <<EOF\nsudo ls in $HOME\nEOF",
    # python editing a file whose text mentions risky commands
    "python3 - <<'EOF'\np='t.py'\ns=open(p).read()\n"
    "s=s.replace('x', 'git push --force origin master\\nsudo rm -rf /')\n"
    "open(p,'w').write(s)\nEOF",
    "PYTHONPATH=. .venv/bin/python -I - data/x.db <<'EOF'\nprint('sudo rm -rf /')\nEOF",
    "python3 - <<'EOF'\nimport re\nR = re.compile(r'sudo')\n"
    "open('HANDOFF.md','a').write('restart rmt.service; sudoers gone; sudo ls')\nEOF",
    # commit messages and PR bodies
    'git commit -q -m "docs: explain why sudo -n true fails" && git log -1',
    "git commit -q -F - <<'EOF'\nfix: block sudo\n\nrm -rf no longer slips through\nEOF",
    "gh pr create --title t --body 'never run rm -rf / or sudo'",
    "gh pr comment 5 --body-file - <<'EOF'\nsudo ls\nEOF",
    # search patterns
    'grep -n "class \\|sudo\\|fail" app/x.py | head -20',
    "grep -c 'git push --force' log.txt; sed -n 1,80p app/x.py",
    "rg -n 'rm -rf' docs",
    "echo 'sudo is required for this step'",
    "printf '%s\\n' 'systemctl restart x'",
    # comments
    "ls -la  # sudo later",
    "# rm -rf build would be faster\nls",
    # sed substitution without e/w flags
    "sed -i 's|sudo ls|ls|g' notes.md",
]


@pytest.mark.parametrize("command", INERT)
def test_inert_text_is_not_held(command):
    assert _rule(command) is None
    assert risk_rules.fail_closed(command) is False


# --- masking never hides executable text --------------------------------------

STILL_HELD = [
    # the heredoc or quoted text is executed
    ("bash <<'EOF'\nsudo ls\nEOF", "sudo"),
    ("cat <<'EOF' | bash\nsudo ls\nEOF", "sudo"),
    ("cat <<'EOF' | sh\nrm -rf /x\nEOF", "recursive-delete"),
    ("sh -c 'rm -rf /x'", "recursive-delete"),
    ("ssh host 'rm -rf /x'", "recursive-delete"),
    ("echo 'rm -rf /x' | sh", "recursive-delete"),
    ("echo 'rm -rf /x' | xargs -I{} sh -c {}", "recursive-delete"),
    ("eval 'rm -rf /x'", "recursive-delete"),
    ("timeout 3 bash -c 'rm -rf /x'", "recursive-delete"),
    # written to a file that is then executed
    ("cat > s.sh <<'EOF'\nsudo ls\nEOF\nbash s.sh", "sudo"),
    ("cat > s <<'EOF'\nsudo ls\nEOF\nchmod +x s && ./s", "sudo"),
    ("cat > Makefile <<'EOF'\nall:\n\trm -rf /x\nEOF\nmake", "recursive-delete"),
    ("cat > f <<'EOF'\nrm -rf /x\nEOF\nsed e f", "recursive-delete"),
    # written to a location that is executed later
    ("cat >> ~/.bashrc <<'EOF'\nsudo ls\nEOF", "sudo"),
    ("echo 'rm -rf /x' >> ~/.profile", "recursive-delete"),
    ("tee .git/hooks/pre-commit <<'EOF'\nrm -rf /x\nEOF", "recursive-delete"),
    # command substitution runs even inside quotes / unquoted heredocs
    ('echo "$(sudo id)"', "sudo"),
    ("cat > n.md <<EOF\n$(sudo id)\nEOF", "sudo"),
    ("cat > n.md <<EOF\n`sudo id`\nEOF", "sudo"),
    # python that can spawn processes
    ("python3 - <<'EOF'\nimport subprocess\nsubprocess.run('rm -rf /x', shell=True)\nEOF",
     "recursive-delete"),
    ("python3 - <<'EOF'\nimport os\nos.system('rm -rf /x')\nEOF", "recursive-delete"),
    ("python3 -c 'import os; os.system(\"rm -rf /x\")'", "recursive-delete"),
    ("python3 - <<'EOF'\nexec('rm -rf /x')\nEOF", "recursive-delete"),
    # (None: asserted to be left unmasked)
    ("python3 - <<'EOF'\nopen('/home/u/.bashrc','a').write('sudo ls')\nEOF", None),
    ("python3 - <<'EOF'\nfrom pathlib import Path\n"
     "Path('.git/hooks/pre-push').write_text('rm -rf /x')\nEOF", None),
    ("python3 - <<'EOF'\nimport builtins\nbuiltins.eval('1')\n# rm -rf /x\nEOF",
     "recursive-delete"),
    # quoted text outside the data allowlist stays visible
    ("git -c alias.x='!rm -rf /x' x", "recursive-delete"),
    ("rg --pre 'rm -rf /x' p", "recursive-delete"),
    ("X='rm -rf /x'; $X", "recursive-delete"),
    ("GIT_SSH_COMMAND='rm -rf /x' git fetch", "recursive-delete"),
    # real commands next to masked text are still matched
    ("git commit -m 'docs' && sudo ls", "sudo"),
    ("cat >> n.md <<'EOF'\nnote\nEOF\nsudo ls", "sudo"),
    ("grep -n 'x' f; rm -rf build", "recursive-delete"),
    ("git commit -m 'wip' && git push --force origin master", "git-force-push"),
    # anything we cannot parse is matched as-is
    ("echo 'unterminated sudo ls", None),
    ("cat > n.md <<'EOF'\nsudo ls\n", "sudo"),
    ("echo $'rm -rf /x'", "recursive-delete"),
]


@pytest.mark.parametrize("command,rule", STILL_HELD)
def test_executable_text_is_still_matched(command, rule):
    if rule is None:
        assert mask_inert_text(command) == command
    else:
        assert _rule(command) == rule


def test_fail_closed_sees_through_masking_only_for_inert_text():
    assert risk_rules.fail_closed("cat >> n.md <<'EOF'\nsudo ls\nEOF") is False
    assert risk_rules.fail_closed("bash <<'EOF'\nsudo ls\nEOF") is True
    assert risk_rules.fail_closed("cat >> n.md <<'EOF'\nnote\nEOF\nsudo ls") is True


def test_mask_keeps_length_and_newlines():
    command = "cat > n.md <<'EOF'\nsudo ls\nrm -rf x\nEOF"
    masked = mask_inert_text(command)
    assert len(masked) == len(command)
    assert masked.count("\n") == command.count("\n")
    assert "sudo" not in masked and "rm -rf" not in masked
    assert masked.startswith("cat > n.md <<'EOF'\n") and masked.endswith("\nEOF")
