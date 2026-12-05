"""Documents that make a promise are pinned to the tree, so they cannot drift quietly.

These tests exist because a limitations file in a sibling project fell out of date and nothing noticed.
"""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP = {".git", ".venv", ".claude", ".github", ".pytest_cache", ".ruff_cache", "engagements", "inputs", "__pycache__"}


def top_folders() -> list[str]:
    return sorted(p.name for p in ROOT.iterdir() if p.is_dir() and p.name not in SKIP)


def test_every_top_folder_has_a_readme():
    """Failure this prevents: a new folder that a newcomer cannot understand."""
    missing = [name for name in top_folders() if not (ROOT / name / "README.md").is_file()]
    assert missing == []


def test_the_readme_layout_table_lists_every_top_folder():
    """Failure this prevents: the README layout table missing a folder that exists."""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    missing = [name for name in top_folders() if f"`{name}/`" not in text]
    assert missing == []


def test_limitations_names_the_current_version():
    """Failure this prevents: docs/limitations.md describing an older release than the one in pyproject.toml."""
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    first_line = (ROOT / "docs" / "limitations.md").read_text(encoding="utf-8").splitlines()[0]
    assert version in first_line


def test_the_changelog_has_an_entry_for_the_current_version():
    """Failure this prevents: shipping a version with no changelog entry."""
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    assert re.search(rf"^## {re.escape(version)}\b", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)


def test_the_readme_and_agents_point_to_the_workflow_table():
    """Failure this prevents: a newcomer who cannot find the 10-step workflow from the README or an agent file."""
    for name in ("README.md", "AGENTS.md"):
        assert "docs/WORKFLOW.md" in (ROOT / name).read_text(encoding="utf-8"), name
    assert "WORKFLOW.md" in (ROOT / "docs" / "README.md").read_text(encoding="utf-8")


def test_the_stage_readme_table_lists_every_stage_folder():
    """Failure this prevents: a stage folder that engines/stages/README.md does not mention."""
    text = (ROOT / "engines" / "stages" / "README.md").read_text(encoding="utf-8")
    folders = [p.name for p in (ROOT / "engines" / "stages").iterdir() if p.is_dir() and p.name != "__pycache__"]
    assert [f for f in folders if f"`{f}/`" not in text] == []


def test_every_path_named_in_the_agent_files_exists():
    """Failure this prevents: CLAUDE.md or AGENTS.md pointing an agent at a file that was moved or deleted."""
    pattern = re.compile(r"`((?:[\w.-]+/)*[\w.-]+\.(?:md|yaml|yml|ps1|py|json|toml))`")
    # a path is checked only when it names a folder or file that exists in the tree at its first segment
    missing = []
    for name in ("CLAUDE.md", "AGENTS.md"):
        for match in pattern.findall((ROOT / name).read_text(encoding="utf-8")):
            first = match.split("/")[0]
            if "/" in match and ((ROOT / first).exists() or first.startswith(".")) and not (ROOT / match).exists():
                missing.append(f"{name}: {match}")
            elif "/" not in match and name == "AGENTS.md" and not (ROOT / match).exists():
                missing.append(f"{name}: {match}")
    assert missing == []


def test_the_agent_files_hold_no_changing_facts():
    """Failure this prevents: PR numbers, commit hashes or test counts creeping into the rules and going stale."""
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    assert not re.search(r"\bPR #\d+|\b[0-9a-f]{7,40}\b(?<![a-z-])|\b\d+ (?:tests|passed)\b", text.replace("`", ""))


def test_the_readme_names_every_implemented_command():
    """Failure this prevents: an implemented command that the README never mentions."""
    commands = [p.stem for p in (ROOT / ".claude" / "commands").glob("*.md")]
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert [c for c in commands if f"/{c}" not in text] == []


def test_every_ignored_drop_folder_has_a_marker_and_a_readme_line():
    """Failure this prevents: a drop folder under inputs/ that Git would not keep or the README does not explain."""
    readme = (ROOT / "inputs" / "README.md").read_text(encoding="utf-8")
    for folder in ("rfp", "supporting", "templates"):
        assert (ROOT / "inputs" / folder / ".gitkeep").is_file()
        assert f"`{folder}/`" in readme
