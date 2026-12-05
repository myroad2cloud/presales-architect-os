# engines/stages/intake

Status: Not built

Workflow step 3: **Intake**. Who acts: AI proposes, person decides.

Read the files in `inputs/` with fixed rules and list suggested requirements, conflicts (for example two deadlines) and open questions, each with the exact source wording. A person accepts or rejects each one.

| | |
|---|---|
| Commands | `/intake` (proposed) |
| Reads | inputs/ |
| Writes | engagements/<id>/intake/ |

See [docs/WORKFLOW.md](../../../docs/WORKFLOW.md) for all steps. Add code here only with tests, and change `Status` in the same change as `config/workflows/workflow.yaml`.
