# engines/

Deterministic code. The AI proposes; this code calculates and validates.

| Folder or file | What it does |
|---|---|
| `core/` ([README](core/README.md)) | Shared code: model, staffing rules, storage, validation, workflow config loader |
| `stages/` ([README](stages/README.md)) | One folder per workflow step, in order. Most are stubs marked "Not built" |
| `cli.py` | The verbs behind the slash commands: `check` and `status` |

The steps and their order are defined once, in `config/workflows/workflow.yaml`, and shown in [docs/WORKFLOW.md](../docs/WORKFLOW.md).

Open this folder when you change a record, a rule or a verb. Add tests in `tests/unit/` first.
