# engines/stages/review

Status: Not built

Workflow step 7: **Review**. Who acts: code reports, AI advises.

Print readiness, blockers and claim verdicts. A fresh AI reviewer may add advice, which is never an approval.

| | |
|---|---|
| Commands | `/review` (proposed) |
| Reads | estimate/, research/ |
| Writes | engagements/<id>/review/ |

See [docs/WORKFLOW.md](../../../docs/WORKFLOW.md) for all steps. Add code here only with tests, and change `Status` in the same change as `config/workflows/workflow.yaml`.
