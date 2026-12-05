"""The check verb reports honestly and saves only a clean plan."""

import json

from engines import cli


def write(tmp_path, slots):
    path = tmp_path / "plan.json"
    path.write_text(
        json.dumps(
            {
                "engagement_id": "demo-1",
                "data_origin": "synthetic",
                "weeks": 3,
                "positions": [{"position_id": "ARC-LEAD-01", "role": "Lead", "slots": slots}],
            }
        ),
        encoding="utf-8",
    )
    return path


def test_a_clean_plan_passes(tmp_path, capsys):
    """Failure this prevents: a valid plan reported as failed."""
    assert cli.main(["check", str(write(tmp_path, [1, 1, 1]))]) == 0
    assert "PASS" in capsys.readouterr().out


def test_a_broken_plan_fails_and_saves_nothing(tmp_path, monkeypatch, capsys):
    """Failure this prevents: saving a plan that breaks a rule."""
    monkeypatch.setattr(cli, "ENGAGEMENTS", tmp_path / "engagements")
    code = cli.main(["check", str(write(tmp_path, [1, 0, 1])), "--save-as", "demo-1", "--reason", "x"])
    assert code == 1
    assert "INTERMITTENT" in capsys.readouterr().out
    assert not (tmp_path / "engagements").exists()


def test_a_clean_plan_is_saved_when_asked(tmp_path, monkeypatch, capsys):
    """Failure this prevents: --save-as doing nothing, or writing outside the store."""
    monkeypatch.setattr(cli, "ENGAGEMENTS", tmp_path / "engagements")
    assert cli.main(["check", str(write(tmp_path, [1, 1, 1])), "--save-as", "demo-1", "--reason", "first"]) == 0
    assert (tmp_path / "engagements" / "demo-1" / "versions" / "v0001.json").is_file()
    assert "not an approval" in capsys.readouterr().out


def test_other_file_types_are_refused(tmp_path, capsys):
    """Failure this prevents: reading arbitrary files as plans."""
    path = tmp_path / "plan.txt"
    path.write_text("{}", encoding="utf-8")
    assert cli.main(["check", str(path)]) == 1
    assert "only .json" in capsys.readouterr().out
