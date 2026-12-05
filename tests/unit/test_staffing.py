"""Each staffing hard constraint rejects a plan that breaks it, and accepts the same plan once fixed."""

from engines.core.model import Position, StaffingPlan
from engines.core.staffing import validate


def make(*positions: tuple[str, str, list[float]], weeks: int = 6) -> StaffingPlan:
    return StaffingPlan(
        engagement_id="demo-1",
        weeks=weeks,
        positions=[Position(position_id=i, role=r, slots=s) for i, r, s in positions],
    )


def codes(plan: StaffingPlan) -> set[str]:
    return {v.code for v in validate(plan)}


def test_a_clean_plan_passes():
    """Failure this prevents: false alarms on a valid plan."""
    assert (
        validate(make(("ARC-LEAD-01", "Lead", [1, 1, 1, 1, 1, 1]), ("ENG-BUILD-01", "Build", [0, 1, 1, 1, 0, 0]))) == []
    )


def test_a_bad_id_is_refused():
    """Failure this prevents: positions without a traceable ID."""
    assert codes(make(("lead1", "Lead", [1, 1, 1, 1, 1, 1]))) == {"BAD_ID"}


def test_a_duplicate_id_is_refused():
    """Failure this prevents: two people hidden behind one row."""
    assert "DUPLICATE_ID" in codes(
        make(("ARC-LEAD-01", "Lead", [1, 1, 0, 0, 0, 0]), ("ARC-LEAD-01", "Lead", [0, 0, 1, 1, 0, 0]))
    )


def test_a_wrong_length_is_refused():
    """Failure this prevents: a missing week silently counted as not assigned."""
    assert codes(make(("ARC-LEAD-01", "Lead", [1, 1, 1]))) == {"WRONG_LENGTH"}


def test_a_fractional_slot_is_refused():
    """Failure this prevents: part-time staffing, which is not allowed even for specialists."""
    assert codes(make(("ARC-LEAD-01", "Lead", [1, 0.5, 1, 1, 1, 1]))) == {"NOT_BINARY"}


def test_a_value_above_one_is_refused():
    """Failure this prevents: headcount two in one row."""
    assert codes(make(("ARC-LEAD-01", "Lead", [2, 1, 1, 1, 1, 1]))) == {"NOT_BINARY"}


def test_a_gap_inside_a_block_is_refused():
    """Failure this prevents: re-mobilising one position, which breaks the one-block rule."""
    assert codes(make(("ARC-LEAD-01", "Lead", [1, 1, 0, 1, 1, 0]))) == {"INTERMITTENT"}


def test_a_split_role_is_refused_and_an_overlap_is_accepted():
    """Failure this prevents: re-hiring the same role under a new ID to dodge the one-block rule."""
    split = make(("ENG-BUILD-01", "Build", [1, 1, 0, 0, 0, 0]), ("ENG-BUILD-02", "Build", [0, 0, 0, 1, 1, 0]))
    assert codes(split) == {"SPLIT_ACROSS_POSITIONS"}
    ramp = make(("ENG-BUILD-01", "Build", [1, 1, 1, 0, 0, 0]), ("ENG-BUILD-02", "Build", [0, 0, 1, 1, 1, 0]))
    assert validate(ramp) == []


def test_different_roles_may_have_separate_blocks():
    """Failure this prevents: the split rule firing across roles."""
    plan = make(("ARC-LEAD-01", "Lead", [1, 1, 0, 0, 0, 0]), ("ENG-BUILD-01", "Build", [0, 0, 0, 1, 1, 0]))
    assert validate(plan) == []
