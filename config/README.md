# config/

Data the code reads. Change a file here only with a reason and a test.

| Folder | Content |
|---|---|
| `schemas/` | JSON Schema generated from the model. Never edit by hand: run `python -m engines.core.validation --export-schemas` |
| `workflows/` | `workflow.yaml`: the 10 steps, their status and who acts. `routing.yaml`: the slash commands, the step each belongs to, and whether it is implemented or only proposed |

Open this folder when you add a command or change a record.
