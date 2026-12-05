"""The workflow config, stage folders, commands and docs/WORKFLOW.md agree, and the status verb tells the truth."""

import copy

import pytest

from engines import cli
from engines.core.model import Position, StaffingPlan
from engines.core.storage import EngagementStore
from engines.core.validation import __main__ as gate
from engines.core.workflow import load_routes, load_steps


def test_the_workflow_gate_passes_on_the_repository():
    """Failure this prevents: config, stage folders, commands and the generated table drifting apart."""
    assert gate.check_workflow() == []
    assert gate.check_workflow_doc() == []
    assert gate.check_routing() == []


def test_there_are_ten_steps_in_order():
    """Failure this prevents: a step dropped or reordered, so the documented 10-step flow no longer holds."""
    assert [s["id"] for s in load_steps()] == list(range(1, 11))


def test_every_step_with_code_has_a_stage_folder_and_readme():
    """Failure this prevents: a step with no place to put its code and no stub saying it is not built."""
    for step in load_steps():
        if step["code"]:
            assert (gate.REPO_ROOT / step["code"] / "README.md").is_file(), step["code"]


def test_a_stale_generated_table_is_refused(tmp_path, monkeypatch):
    """Failure this prevents: someone editing WORKFLOW.md by hand so it no longer matches the config."""
    edited = tmp_path / "WORKFLOW.md"
    edited.write_text(gate.WORKFLOW_DOC.read_text(encoding="utf-8").replace("Not built", "Built", 1), encoding="utf-8")
    monkeypatch.setattr(gate, "WORKFLOW_DOC", edited)
    assert any("out of date" in p for p in gate.check_workflow_doc())


@pytest.mark.parametrize(
    ("mutate", "expected"),
    [
        (lambda steps: steps[2].update(status="built"), "no command for it is implemented"),
        (lambda steps: steps[4].update(status="proposed"), "has an implemented command"),
        (lambda steps: steps[0].update(actor="a robot"), "actor must be one of"),
        (lambda steps: steps[0].update(status="done"), "status must be one of"),
        (lambda steps: steps[7].update(code="engines/stages/missing"), "README.md is missing"),
    ],
)
def test_a_broken_workflow_is_refused(monkeypatch, mutate, expected):
    """Failure this prevents: a status, actor or folder that claims more than the commands and files show."""
    steps = copy.deepcopy(load_steps())
    mutate(steps)
    monkeypatch.setattr(gate, "load_steps", lambda: steps)
    assert any(expected in p for p in gate.check_workflow())


def test_a_route_for_a_missing_step_is_refused(monkeypatch):
    """Failure this prevents: a command attached to a step that does not exist."""
    routes = copy.deepcopy(load_routes())
    routes[-1]["step"] = 42
    monkeypatch.setattr(gate, "load_routes", lambda: routes)
    assert any("step 42" in p for p in gate.check_workflow())


def test_status_lists_the_steps_and_what_is_built(capsys):
    """Failure this prevents: /status hiding that most steps are not built."""
    assert cli.main(["status"]) == 0
    out = capsys.readouterr().out
    assert "/check" in out and "/status" in out
    assert out.count("Not built") >= 6 and "Partly built" in out and "By hand" in out
    assert "Next step to build: 1 Set up" in out


def test_status_for_an_engagement_shows_which_steps_have_data(tmp_path, monkeypatch, capsys):
    """Failure this prevents: /status claiming data exists for a step whose folder is empty."""
    monkeypatch.setattr(cli, "ENGAGEMENTS", tmp_path)
    plan = StaffingPlan(
        engagement_id="demo-1", weeks=2, positions=[Position(position_id="ARC-LEAD-01", role="Lead", slots=[1, 1])]
    )
    EngagementStore(tmp_path, "demo-1").save(plan, "first")
    assert cli.main(["status", "--id", "demo-1"]) == 0
    out = capsys.readouterr().out
    setup_row = next(line for line in out.splitlines() if line.strip().startswith("1 "))
    estimate_row = next(line for line in out.splitlines() if line.strip().startswith("5 "))
    assert setup_row.rstrip().endswith("yes") and estimate_row.rstrip().endswith("no")
    assert "Saved versions: 1. Version chain: PASS." in out


def test_status_refuses_an_unknown_or_unsafe_engagement(tmp_path, monkeypatch, capsys):
    """Failure this prevents: path traversal or a misleading report for an engagement that does not exist."""
    monkeypatch.setattr(cli, "ENGAGEMENTS", tmp_path)
    assert cli.main(["status", "--id", "nope-1"]) == 1
    assert cli.main(["status", "--id", "../x"]) == 1
    assert "FAIL" in capsys.readouterr().out
