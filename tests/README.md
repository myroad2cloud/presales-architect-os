# tests/

| Folder | Content |
|---|---|
| `unit/` | Fast tests: the model, the staffing rules, storage, the check verb, the three guards and the docs-drift tests |
| `evals/` | Reserved for acceptance evaluations. Empty in release 0.1 |

Every test starts with a line `Failure this prevents: ...`, so a later reader knows why it exists.

Run all of them with `.venv\Scripts\python.exe -m pytest -q`, or run every gate with `pwsh scripts/validate.ps1`.
