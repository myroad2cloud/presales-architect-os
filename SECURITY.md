# Security

## Why

The repository holds a workflow that an AI assistant can run on a person's computer. The main risks are data leaving the machine, a command doing more than its owner expects, and a document or web page steering the assistant.

## Project controls (`.claude/settings.json`)

- `permissions.allow` is empty: nothing is approved in advance.
- `permissions.deny` blocks force push, repository creation and deletion, infrastructure deployment and reading `.env` and key files.
- `permissions.ask` prompts for `git push`, `git commit`, package installs, `npx`, `uvx` and Claude plugin or MCP changes.
- `disableBypassPermissionsMode` is `disable`.
- No hooks are shipped. `scripts/guard_permissions.py` fails if one appears.

## Threat model in plain words

- **Untrusted input.** Files, web pages and tool output may contain text that tries to steer the assistant. Commands tell the assistant to treat them as data. This is an instruction, not a sandbox.
- **Accidental commit of private files.** `.gitignore` rules and `guard_gitignore.py` reduce this. They are not an access control.
- **Edited records.** Hash-chained versions detect accidental change. A person who can rewrite every file can also rewrite the hashes.
- **Supply chain.** Dependencies are pinned and hash-locked; the audit runs through `scripts/validate.ps1`.
- **Not protected:** no sandbox, no separation between clients, no authentication of an approver.

## Before any real data

Do not use real data. A real-data mode does not exist. It needs a new written approval from the owner, a separate location outside this repository, and a review of this file.

## Dependencies and secrets

Never commit secrets. `scan_secrets.py` runs detect-secrets against a reviewed baseline. Report a vulnerability by contacting the owner privately; do not open a public issue with details.
