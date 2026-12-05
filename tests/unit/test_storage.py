"""Versions are immutable, chained and verified."""

import json

import pytest

from engines.core.model import Position, StaffingPlan
from engines.core.storage import EngagementStore, StoreError


def plan(weeks: int = 2) -> StaffingPlan:
    return StaffingPlan(
        engagement_id="demo-1",
        weeks=weeks,
        positions=[Position(position_id="ARC-LEAD-01", role="Lead", slots=[1] * weeks)],
    )


def test_save_load_and_verify(tmp_path):
    """Failure this prevents: a saved plan that cannot be read back or fails its own check."""
    store = EngagementStore(tmp_path, "demo-1")
    assert store.save(plan(), "first draft") == 1
    assert store.save(plan(3), "longer") == 2
    assert store.load().weeks == 3
    assert store.load(1).weeks == 2
    assert store.verify() == []


def test_an_edited_version_is_detected(tmp_path):
    """Failure this prevents: a hand edit of canonical data going unnoticed."""
    store = EngagementStore(tmp_path, "demo-1")
    store.save(plan(), "first draft")
    path = tmp_path / "demo-1" / "versions" / "v0001.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record["plan"]["weeks"] = 99
    path.write_text(json.dumps(record), encoding="utf-8")
    assert any("does not match its hash" in p for p in store.verify())


def test_a_broken_chain_is_detected(tmp_path):
    """Failure this prevents: a removed or swapped earlier version."""
    store = EngagementStore(tmp_path, "demo-1")
    store.save(plan(), "one")
    store.save(plan(), "two")
    (tmp_path / "demo-1" / "versions" / "v0001.json").unlink()
    assert store.verify()


@pytest.mark.parametrize("bad", ["../x", "A", "a b", "", "x" * 41])
def test_a_bad_engagement_id_is_refused(tmp_path, bad):
    """Failure this prevents: path traversal through the engagement id."""
    with pytest.raises(StoreError):
        EngagementStore(tmp_path, bad)


def test_a_reason_is_required(tmp_path):
    """Failure this prevents: a version with no recorded reason."""
    with pytest.raises(StoreError):
        EngagementStore(tmp_path, "demo-1").save(plan(), "  ")
