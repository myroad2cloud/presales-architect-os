# 01 Staffing rules

These override templates, skills and optimisation preferences. Code: `engines/core/staffing/rules.py`. Tests: `tests/unit/test_staffing.py`.

| Rule | Violation code | State |
|---|---|---|
| One row and a unique ID per position, such as `ARC-LEAD-01` | `BAD_ID`, `DUPLICATE_ID` | Enforced |
| One slot for every week | `WRONG_LENGTH` | Enforced |
| Every slot is the whole number 0 or 1 | `NOT_BINARY` | Enforced |
| At most one uninterrupted block per position | `INTERMITTENT` | Enforced |
| No split of one role across positions whose blocks do not overlap | `SPLIT_ACROSS_POSITIONS` | Enforced |
| Idle committed days stay visible and costed | none | Not built (needs cost) |
| Holidays and leave change capacity, not continuity | none | Not built (needs calendar) |

## Split test

For every pair of assigned positions with the same role: if one block ends before the other starts, with or without a gap, reject the pair. A ramp where the blocks overlap is accepted.

## Known limits of this release

The test compares role names only. Tower and skill sets are not yet part of the record. An exception needs a written approval from a person and has no code path, so a plan that needs one is refused.

## Change control

Never relax a rule to make a plan pass. A change to a rule needs the owner's approval record and new tests.
