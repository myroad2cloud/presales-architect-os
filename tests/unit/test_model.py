"""The canonical records are strict and synthetic only."""

import pytest
from pydantic import ValidationError

from engines.core.model import StaffingPlan


def plan(**changes):
    base = {
        "engagement_id": "demo-1",
        "data_origin": "synthetic",
        "weeks": 2,
        "positions": [{"position_id": "ARC-LEAD-01", "role": "Lead", "slots": [1, 1]}],
    }
    return {**base, **changes}


def test_a_valid_plan_loads():
    """Failure this prevents: a good plan being refused by the model."""
    assert StaffingPlan.model_validate_json(__import__("json").dumps(plan())).weeks == 2


@pytest.mark.parametrize(
    "bad",
    [
        {"data_origin": "customer"},
        {"unknown_field": 1},
        {"engagement_id": "../escape"},
        {"weeks": 0},
    ],
)
def test_a_bad_record_is_refused(bad):
    """Failure this prevents: real-data origin, unknown fields, path-like IDs or empty plans entering the record."""
    with pytest.raises(ValidationError):
        StaffingPlan.model_validate_json(__import__("json").dumps(plan(**bad)))
