# scripts/

Gates and guards. All guards use only the Python standard library.

| File | What it does |
|---|---|
| `validate.ps1` | Runs every gate: guards, lint, format, tests, workspace, secrets, dependency audit. Installs and changes nothing |
| `lint_commands.py` | Checks every file in `.claude/commands/` against the command template and refuses wording that tells the assistant to push, merge, deploy or approve |
| `guard_permissions.py` | `.claude/settings.json` must equal the allowlists in this file. A change must edit both in the same diff |
| `guard_gitignore.py` | The required ignore rules must stay and no other `!negation` may appear |
| `scan_secrets.py` | Fails on any detect-secrets finding that is not in the reviewed `.secrets.baseline` |

Open this folder when a gate fails or when you change a command, a permission or an ignore rule.
