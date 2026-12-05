"""Skills are well formed, listed in the index, pre-approve nothing, and state facts that match the code."""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".claude" / "skills"
SECTIONS = ("Role", "Task", "Context", "Format", "Exclude")


def skill_dirs() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir() if p.is_dir())


def split(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "the file must start with front matter"
    end = text.index("\n---\n", 4)
    return yaml.safe_load(text[4:end]), text[end + 5 :]


def test_there_is_at_least_one_skill():
    """Failure this prevents: the skills folder and index silently emptying."""
    assert skill_dirs()


@pytest.mark.parametrize("folder", skill_dirs(), ids=lambda p: p.name)
def test_each_skill_is_well_formed(folder):
    """Failure this prevents: a skill the assistant cannot load, or one that quietly pre-approves tools."""
    path = folder / "SKILL.md"
    assert path.is_file(), f"{folder.name} has no SKILL.md"
    meta, body = split(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
    assert meta.get("name") == folder.name
    assert "Use when" in str(meta.get("description", ""))
    assert "allowed-tools" not in meta, "skills must not pre-approve tools"
    for section in SECTIONS:
        assert re.search(rf"^#{{2,3}} {section}\s*$", body, re.M), f"{folder.name} is missing '## {section}'"
    exclude = body[re.search(r"^#{2,3} Exclude\s*$", body, re.M).start() :]
    assert "ynthetic data only" in exclude and "nvent" in exclude, (
        "Exclude must say synthetic data only, no invented figures"
    )


def test_the_index_lists_every_skill_and_only_real_ones():
    """Failure this prevents: a skill missing from the index, or the index promising a skill that does not exist."""
    index = (SKILLS / "README.md").read_text(encoding="utf-8")
    built = index.split("## Planned, not created")[0]
    listed = set(re.findall(r"^\| `([\w-]+)` \|", built, re.M))
    assert listed == {p.name for p in skill_dirs()}
    planned = set(re.findall(r"^\| `([\w-]+)` \|", index.split("## Planned, not created")[1], re.M))
    assert not planned & {p.name for p in skill_dirs()}, "a planned skill already exists: move it to the built table"


def test_the_staffing_skill_names_exactly_the_codes_the_validator_can_raise():
    """Failure this prevents: the skill explaining a violation code that no longer exists, or missing a new one."""
    source = (ROOT / "engines" / "core" / "staffing" / "rules.py").read_text(encoding="utf-8")
    in_code = set(re.findall(r'Violation\(\s*"([A-Z_]+)"', source))
    skill = (SKILLS / "staffing-rules-review" / "SKILL.md").read_text(encoding="utf-8")
    in_table = set(re.findall(r"^\| `([A-Z_]+)` \|", skill, re.M))
    assert in_code == in_table and len(in_code) == 6


def test_the_approval_skill_never_lets_the_assistant_approve():
    """Failure this prevents: the approval skill being edited so that it fills in or implies an approval."""
    text = (SKILLS / "approval-records" / "SKILL.md").read_text(encoding="utf-8")
    assert "Never fill in `approver`, `date` or `decision`" in text
    assert "I have not recorded or implied any approval." in text
    assert (ROOT / "docs" / "approvals" / "TEMPLATE.yaml").is_file()
