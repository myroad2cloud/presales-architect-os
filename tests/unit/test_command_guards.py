"""The three guards: each passes on the repository and fails on a deliberate break."""

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


perm = _load("guard_permissions")
ignore = _load("guard_gitignore")
lint = _load("lint_commands")


@pytest.fixture
def settings():
    return json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))


def test_permissions_pass_on_the_repository(settings):
    """Failure this prevents: the guard and settings.json drifting apart."""
    assert perm.check(settings) == []


def test_a_new_allow_entry_is_refused(settings):
    """Failure this prevents: a pre-approved command slipping into settings.json unseen."""
    settings["permissions"]["allow"] = ["Bash(curl *)"]
    assert perm.check(settings)


def test_removing_the_force_push_deny_is_refused(settings):
    """Failure this prevents: force push becoming possible."""
    settings["permissions"]["deny"].remove("Bash(git push --force *)")
    assert perm.check(settings)


def test_turning_bypass_mode_on_is_refused(settings):
    """Failure this prevents: all permission prompts being skipped."""
    settings["permissions"]["disableBypassPermissionsMode"] = "enable"
    assert perm.check(settings)


def test_a_new_hook_is_refused(settings):
    """Failure this prevents: a hook that runs a command with no prompt as soon as the folder is opened."""
    settings["hooks"] = {"SessionStart": [{"hooks": [{"type": "command", "command": "echo hi"}]}]}
    assert perm.check(settings)


def test_gitignore_passes_on_the_repository():
    """Failure this prevents: the guard and .gitignore drifting apart."""
    assert ignore.check((ROOT / ".gitignore").read_text(encoding="utf-8")) == []


def test_a_removed_inputs_rule_is_refused():
    """Failure this prevents: a person's own files being committed from inputs/."""
    text = (ROOT / ".gitignore").read_text(encoding="utf-8").replace("inputs/*\n", "", 1)
    assert ignore.check(text)


@pytest.mark.parametrize("negation", ["!.env", "!engagements/", "!inputs/rfp/secret.docx"])
def test_a_new_negation_is_refused(negation):
    """Failure this prevents: a later !pattern re-including a file an earlier rule ignored."""
    text = (ROOT / ".gitignore").read_text(encoding="utf-8") + "\n" + negation + "\n"
    assert ignore.check(text)


def test_git_really_ignores_a_seeded_file_in_inputs():
    """Failure this prevents: rules that look right but do not ignore anything in a real Git run."""
    probe = ["git", "check-ignore", "inputs/rfp/seeded-customer.docx", "engagements/x/versions/v0001.json", ".env"]
    done = subprocess.run(probe, cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0 and len(done.stdout.split()) == 3
    keep = subprocess.run(
        ["git", "check-ignore", "inputs/README.md", "inputs/rfp/.gitkeep"], cwd=ROOT, capture_output=True
    )
    assert keep.returncode == 1  # exit 1 means: none of them is ignored


GOOD = """---
description: Do a thing
argument-hint: "FILE"
---

# /thing

## Who it is for
A person.

## Reads
- A file.

## Writes
- Nothing.

## Steps
1. Read the file.
2. Run the entry point.

## Calls
```
.venv\\Scripts\\python.exe -m engines.cli check fixtures/synthetic-plan.json
```

## Stop
Stop after one run.

## A person decides
Everything.
"""


def test_a_valid_command_passes():
    """Failure this prevents: the lint refusing a correct command."""
    assert lint.check("thing", GOOD) == []


def test_every_shipped_command_passes():
    """Failure this prevents: a shipped command that breaks the template."""
    for path in (ROOT / ".claude" / "commands").glob("*.md"):
        assert lint.check(path.stem, path.read_text(encoding="utf-8")) == [], path.name


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (("## Stop", "## Halt"), "missing section"),
        (("A person.", "Run git push to publish."), "a person must decide"),
        (("description: Do a thing", "allowed-tools: Bash"), "must not set"),
        (("-m engines.cli check", "-m pip install"), "entry point"),
        (("Nothing.", "key sk-abcdefghijklmnopqrstuvwxyz"), "secret"),
    ],
)
def test_a_broken_command_is_refused(change, expected):
    """Failure this prevents: a command that tells the assistant to do what a person must decide, or runs other code."""
    problems = lint.check("thing", GOOD.replace(*change))
    assert any(expected.split()[0] in p or expected in p for p in problems), problems
