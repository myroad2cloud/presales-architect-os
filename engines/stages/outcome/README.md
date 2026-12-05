# engines/stages/outcome

Status: Not built

Workflow step 10: **Outcome**. Who acts: person.

Record won, lost, no decision or withdrawn against a snapshot. It changes no estimate.

| | |
|---|---|
| Commands | `/outcome` (proposed) |
| Reads | a snapshot |
| Writes | engagements/<id>/outcome.json |

See [docs/WORKFLOW.md](../../../docs/WORKFLOW.md) for all steps. Add code here only with tests, and change `Status` in the same change as `config/workflows/workflow.yaml`.
