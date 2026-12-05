# Approval records

An approval is a file a **person** writes by hand. No code and no assistant creates one, signs one or infers one.

1. Copy `TEMPLATE.yaml` to `APR-001.yaml` (then `APR-002.yaml`, and so on).
2. Fill in every field yourself. Leave `decision: pending` until you decide.
3. Commit it in the same change as the thing it authorises.

`APR-001` should record the data rule: synthetic data only, and who may change that. It does not exist yet. Until a person writes it, treat the data rule in `CLAUDE.md` as a draft owner instruction, not a signed approval.
