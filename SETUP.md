# Setup (Windows, PowerShell 7)

## 1. What you need

- Windows with PowerShell 7 and Git.
- Python 3.13 and [uv](https://docs.astral.sh/uv/).
- Optional: [Claude Code](https://claude.com/claude-code) to use the `/check` command.

## 2. Install

These commands download packages from PyPI, so run them only when you are ready.

```powershell
uv venv .venv --python 3.13
uv pip compile requirements.in --generate-hashes -o requirements.lock
uv pip sync requirements.lock --require-hashes --python .venv\Scripts\python.exe
```

Review the generated `requirements.lock` before you commit it. Updating a dependency later: edit `requirements.in`, regenerate the lock, run the gates. To roll back, restore both files and sync again. To uninstall, delete `.venv`.

## 3. Put your files in `inputs/`

Release 0.1 does not read `inputs/` yet. The folder is ready for later releases. It accepts **synthetic data only**.

## 4. Run the workflow

```powershell
.venv\Scripts\python.exe -m engines.cli check fixtures/synthetic-plan.json
```

In Claude Code: `/check fixtures/synthetic-plan.json`.

To save a clean plan as a draft version: add `--save-as my-bid --reason "first draft"`.

## 5. Check your work

```powershell
pwsh scripts/validate.ps1            # all gates
pwsh scripts/validate.ps1 -Offline   # skips the dependency audit, which needs the network
```

A gate that did not run is reported as NOT RUN, and the run is not a release pass.

## 6. If something goes wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| `BLOCKED  .venv is missing` | No virtual environment yet | Do step 2 |
| `guard_permissions: FAIL` | `.claude/settings.json` changed | Edit the allowlist in `scripts/guard_permissions.py` in the same change, or undo the edit |
| `guard_gitignore: FAIL` | A rule was removed or a `!negation` added | Restore the rule, or update `scripts/guard_gitignore.py` in the same change |
| `lint_commands: FAIL` | A command file broke the template | Use `.claude/commands/check.md` as the model |
| `workspace: FAIL` about the schema | The model changed | Run `python -m engines.core.validation --export-schemas` |
| `secrets` reports a new finding | A string looks like a secret | Remove it, or have a person review it into `.secrets.baseline` |
| `os.link` error on save | The folder is on a file system without hard links | Use a local NTFS folder |
