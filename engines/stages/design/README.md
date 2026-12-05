# engines/stages/design

Status: Not built

Workflow step 4: **Design**. Who acts: person.

Record the architecture decisions a person makes. It has no slash command: the original design kept this step in a web app. Decide whether to build a checklist command or a small web page.

| | |
|---|---|
| Commands | none |
| Reads | intake/ |
| Writes | engagements/<id>/design/ |

See [docs/WORKFLOW.md](../../../docs/WORKFLOW.md) for all steps. Add code here only with tests, and change `Status` in the same change as `config/workflows/workflow.yaml`.
