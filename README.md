# Presales Architect OS

*Pre-sales planning where the AI proposes, the code checks, and a person decides.*

Release 0.1.1 (foundation and workflow spine). **Built and self-tested by the builder; not independently reviewed; not production ready. Synthetic data only.**

## Start here

1. **The workflow:** [docs/WORKFLOW.md](docs/WORKFLOW.md) lists the 10 steps, the command for each, who acts and what is built.
2. **Set up:** [SETUP.md](SETUP.md) creates `.venv`.
3. **See where you are:** run `/status` in Claude Code, or `.venv\Scripts\python.exe -m engines.cli status`.

## What this is

A local workspace for pre-sales planning in ten steps. The AI proposes, the code calculates and validates, and a person decides. Today one slice is built: a staffing plan can be checked against the staffing rules and saved as an immutable, hash-chained version. The rules refuse part-time slivers, more than one block per position, and re-hiring the same role under a new ID.

```
 1 Set up -> 2 Drop files -> 3 Intake -> 4 Design -> 5 Estimate
                                                         |
 10 Outcome <- 9 Approve <- 8 Export <- 7 Review <- 6 Research
```

| Marker | Meaning |
|---|---|
| Built | Code, command and tests exist |
| Partly built | Some of the step exists (step 5: the staffing check) |
| Not built | Only a stub folder and a line in the workflow table |
| By hand | A person does it; no code (steps 2 and 9) |

## Does it work?

It does one thing today: validate a staffing plan and optionally save it, and show the workflow status. Unit tests cover each rule, the storage chain, the guards, the workflow table and the documents. It does not estimate cost, build a schedule or produce a bid pack yet. Those steps are marked Not built in [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Quick start (Windows, PowerShell 7)

1. Follow [SETUP.md](SETUP.md) to create `.venv`.
2. Run the check on the sample plan:

```powershell
.venv\Scripts\python.exe -m engines.cli check fixtures/synthetic-plan.json
```

3. Or open the folder in Claude Code and run `/check fixtures/synthetic-plan.json`.
4. Run every gate: `pwsh scripts/validate.ps1`.

> [!IMPORTANT]
> This repository accepts **synthetic (made-up) data only**. `inputs/` and `engagements/` are ignored by Git as a convenience, not as an access control. Do not put real customer, employer or personal material anywhere in this folder.

## Which files to edit by hand

| File | What to change |
|---|---|
| `CLAUDE.md` | The rules the assistant follows |
| `config/workflows/workflow.yaml` | The 10 steps, their status and who acts. Then run `python -m engines.core.validation --export-workflow` |
| `config/workflows/routing.yaml` | Which commands exist and which step each belongs to (also add or remove the file in `.claude/commands/`) |
| `fixtures/synthetic-plan.json` | The sample plan used by tests and the workspace gate |
| `docs/limitations.md` | What does not work yet. Keep it current when you build something |

Never edit files under `engagements/` or `config/schemas/` by hand.

## Starting over and staying up to date

- Delete an engagement by removing its folder under `engagements/` (it holds only local drafts).
- After a change to a model, run `python -m engines.core.validation --export-schemas`, then the gates.
- Update dependencies only after review: edit `requirements.in`, regenerate `requirements.lock`, then validate.

## What does not exist yet

Cost, scheduling, scenarios, a bid pack, model-based reading of documents, any approval workflow, multi-user use or hosting. No licence has been chosen, so reuse is not permitted until the owner decides. See [docs/limitations.md](docs/limitations.md).

## Layout

| Path | Content |
|---|---|
| `engines/` ([README](engines/README.md)) | Deterministic code. `core/` is shared (model, storage, staffing, validation); `stages/` has one folder per workflow step; `cli.py` holds the verbs |
| `config/` ([README](config/README.md)) | Data the code reads: schemas, the workflow steps and command routing |
| `fixtures/` ([README](fixtures/README.md)) | Synthetic inputs for tests and demos |
| `tests/` ([README](tests/README.md)) | Unit tests and a place for acceptance evaluations |
| `scripts/` ([README](scripts/README.md)) | Gates and guards |
| `specifications/` ([README](specifications/README.md)) | The rules in full, loaded when needed |
| `docs/` ([README](docs/README.md)) | The workflow table, approvals, validation reports, limitations, archive, proposals |
| `.claude/` | Slash commands (`commands/`), skills (`skills/`, [index](.claude/skills/README.md)) and permissions (`settings.json`) |
| `.github/` | CI and the pull request template |
| `inputs/` | Your local drop folder (ignored by Git) |
| Root files | `CLAUDE.md` and `AGENTS.md` (assistant rules), `CONTRIBUTING.md`, `SETUP.md`, `SECURITY.md`, `CHANGELOG.md`, `pyproject.toml`, `requirements.in` |

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Acknowledgements

The command template, the guard design and the documentation style were adapted from the owner's earlier Azure AI Architect OS project and from the structure ideas in an MIT-licensed job-search framework. No customer or employer material was copied.

## Licence

None chosen yet. All rights reserved until the owner decides.
