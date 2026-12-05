"""Canonical records. Strict: unknown fields are refused, and data_origin can only be synthetic (synthetic data only).

A position is one row with one unique ID. Its slots hold one value per week. The model accepts any number in a slot
on purpose, so that the staffing validator can report a fractional or out-of-range value by code instead of the
model failing with a generic error.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Position(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    position_id: str = Field(description="Unique ID such as ARC-LEAD-01")
    role: str = Field(min_length=1, description="Role name; positions with the same role are checked for splits")
    slots: list[float] = Field(description="One value per week: 1 assigned, 0 not assigned")


class StaffingPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    engagement_id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{1,39}$")
    data_origin: Literal["synthetic"] = "synthetic"
    weeks: int = Field(ge=1, le=260)
    positions: list[Position]
