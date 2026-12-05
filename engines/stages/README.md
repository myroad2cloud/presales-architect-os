# engines/stages/

One folder per workflow step, in the order of the workflow. A stage folder holds the code for that step only. Anything several steps share lives in [`../core/`](../core/README.md).

| Folder | Step | Status is set in |
|---|---|---|
| `setup/` | 1 Set up | `config/workflows/workflow.yaml` |
| `intake/` | 3 Intake | same |
| `design/` | 4 Design | same |
| `estimate/` | 5 Estimate | same |
| `research/` | 6 Research | same |
| `review/` | 7 Review | same |
| `export/` | 8 Export | same |
| `outcome/` | 10 Outcome | same |

Steps 2 (drop files) and 9 (approve) have no code: a person does them by hand.

Each stage README starts with a `Status:` line. The workspace gate fails if that line disagrees with `workflow.yaml`. Open this folder when you start building a step.
