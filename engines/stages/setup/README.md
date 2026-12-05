# engines/stages/setup

Status: Not built

Workflow step 1: **Set up**. Who acts: code.

Create an engagement folder and its first version record, so every later step has a place to write.

| | |
|---|---|
| Commands | `/setup` (proposed) |
| Reads | nothing |
| Writes | engagements/<id>/versions/ |

See [docs/WORKFLOW.md](../../../docs/WORKFLOW.md) for all steps. Add code here only with tests, and change `Status` in the same change as `config/workflows/workflow.yaml`.
