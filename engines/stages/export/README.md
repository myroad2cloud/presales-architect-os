# engines/stages/export

Status: Not built

Workflow step 8: **Export**. Who acts: code.

Save an immutable snapshot and build the draft pack with release checks. Customer and internal views are separate.

| | |
|---|---|
| Commands | `/export` (proposed) |
| Reads | a saved snapshot |
| Writes | engagements/<id>/exports/ |

See [docs/WORKFLOW.md](../../../docs/WORKFLOW.md) for all steps. Add code here only with tests, and change `Status` in the same change as `config/workflows/workflow.yaml`.
