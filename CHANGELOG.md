# Changelog

## 0.1.2 Skills

- Two skills: `staffing-rules-review` (explains each `/check` violation code and the compliant fixes) and `approval-records` (how a person records an approval; the assistant never does).
- `.claude/skills/README.md` indexes built and planned skills and sets the rules every skill follows (no `allowed-tools`, Role-Task-Context-Format-Exclude).
- `tests/unit/test_skills.py` checks skill form, the index, and that the violation codes in the skill match the validator.

## 0.1.1 Workflow spine

- The 10-step workflow is defined once in `config/workflows/workflow.yaml`; every command in `routing.yaml` names its `step`.
- `docs/WORKFLOW.md` shows a table generated from that config. The workspace gate fails if it is out of date.
- Shared code moved to `engines/core/` (model, storage, staffing, validation); one stub folder per step in `engines/stages/`, each with a `Status:` line the gate checks.
- New verb and command `/status`: lists the steps, what is built, and which steps have data for an engagement.
- README opens with a Start here block and the step flow.

## 0.1.0 Foundation

- Strict canonical records: `Position` and `StaffingPlan`; `data_origin` can only be `synthetic` (`engines/core/model`).
- Staffing validator for the hard constraints: unique IDs, slots of 0 or 1, one block per position, no split role (`engines/core/staffing`).
- Immutable hash-chained versions through `EngagementStore`, with a chain check (`engines/core/storage`).
- One slash command, `/check`, over the verb `python -m engines.cli check`.
- Guards: command lint, permission allowlist, `.gitignore` allowlist, secrets scan (`scripts/`).
- Workspace gate: schema, routing, command files and the synthetic fixture agree (`python -m engines.core.validation`).
- Tests that pin the README, folder READMEs, limitations and changelog to the tree.
- CI for pull requests and pushes to `main`.
