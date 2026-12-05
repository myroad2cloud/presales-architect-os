"""Staffing hard constraints. Never relax a rule to make a plan pass. See specifications/01-staffing-rules.md.

Rules enforced here:
- one row and one unique ID per position (BAD_ID, DUPLICATE_ID)
- one slot for every week (WRONG_LENGTH)
- every slot is the whole number 0 or 1 (NOT_BINARY)
- at most one uninterrupted block per position (INTERMITTENT)
- no split of one role across positions whose blocks do not overlap (SPLIT_ACROSS_POSITIONS)

An exception to the split rule needs a human approval and is not built in this release, so such a plan is refused.
"""

import re
from dataclasses import dataclass
from itertools import combinations

from engines.core.model import Position, StaffingPlan

ID_PATTERN = re.compile(r"^[A-Z]{2,5}-[A-Z]{2,5}-\d{2}$")


@dataclass(frozen=True)
class Violation:
    code: str
    positions: tuple[str, ...]
    message: str

    def __str__(self) -> str:
        return f"{self.code} [{', '.join(self.positions)}]: {self.message}"


def _is_binary(value: float) -> bool:
    return value == 0 or value == 1


def _block(slots: list[float]) -> tuple[int, int] | None:
    assigned = [i for i, v in enumerate(slots) if v == 1]
    return (assigned[0], assigned[-1]) if assigned else None


def _own_violations(position: Position, weeks: int) -> list[Violation]:
    found = []
    pid = position.position_id
    if not ID_PATTERN.match(pid):
        found.append(Violation("BAD_ID", (pid,), "expected an ID such as ARC-LEAD-01"))
    if len(position.slots) != weeks:
        found.append(Violation("WRONG_LENGTH", (pid,), f"{len(position.slots)} slots for {weeks} weeks"))
        return found
    if not all(_is_binary(v) for v in position.slots):
        found.append(Violation("NOT_BINARY", (pid,), "every slot must be the whole number 0 or 1"))
        return found
    block = _block(position.slots)
    if block and any(v == 0 for v in position.slots[block[0] : block[1] + 1]):
        found.append(Violation("INTERMITTENT", (pid,), "more than one assignment block"))
    return found


def validate(plan: StaffingPlan) -> list[Violation]:
    found: list[Violation] = []
    seen: set[str] = set()
    for position in plan.positions:
        if position.position_id in seen:
            found.append(Violation("DUPLICATE_ID", (position.position_id,), "each position needs its own row"))
        seen.add(position.position_id)
        found += _own_violations(position, plan.weeks)
    clean = [p for p in plan.positions if not _own_violations(p, plan.weeks) and _block(p.slots)]
    for a, b in combinations(clean, 2):
        if a.role != b.role:
            continue
        (a0, a1), (b0, b1) = _block(a.slots), _block(b.slots)
        if a1 < b0 or b1 < a0:
            found.append(
                Violation(
                    "SPLIT_ACROSS_POSITIONS",
                    (a.position_id, b.position_id),
                    f"role '{a.role}' has two blocks that never overlap",
                )
            )
    return found
