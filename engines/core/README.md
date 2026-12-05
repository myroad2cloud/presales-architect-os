# engines/core/

Code every workflow step shares. The AI proposes; this code calculates and validates.

| Folder or file | What it does |
|---|---|
| `model/` | Strict records: `Position` and `StaffingPlan`. `data_origin` can only be `synthetic` |
| `staffing/` | The staffing hard constraints and their violation codes |
| `storage/` | `EngagementStore`: immutable, hash-chained versions. The only way to write canonical data |
| `validation/` | The workspace gate: schema, routing, workflow, command files and fixture agree |
| `workflow.py` | Reads `config/workflows/` and builds the table in `docs/WORKFLOW.md` |

Open this folder when you change a record, a rule or the workflow config. Step-specific code goes in [`../stages/`](../stages/README.md), not here.
