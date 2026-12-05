# engines/stages/estimate

Status: Partly built

Workflow step 5: **Estimate**. Who acts: code.

Break the work into tasks, schedule whole people week by week under the staffing rules, check the result with an independent validator, then calculate cost, margin and scenarios.

| | |
|---|---|
| Commands | `/check`, `/estimate` (proposed) |
| Reads | accepted plan |
| Writes | engagements/<id>/estimate/ |

## What exists today

The staffing check runs through `/check` and lives in `engines/core/staffing/`. Scheduling, cost, margins and scenarios are not built.

See [docs/WORKFLOW.md](../../../docs/WORKFLOW.md) for all steps. Add code here only with tests, and change `Status` in the same change as `config/workflows/workflow.yaml`.
