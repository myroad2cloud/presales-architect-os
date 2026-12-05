# .claude/skills/

Skills are short instruction packs the assistant loads when a request matches. Each skill is a folder with a `SKILL.md`. The folder name equals the skill's `name`.

## Skills in this repository

| Skill | Use it when | Workflow step | Status |
|---|---|---|---|
| `staffing-rules-review` | A plan failed `/check`, or someone asks what a violation code means and how to fix it | 5 Estimate | Built |
| `approval-records` | Anyone asks about approving, signing off, authorising or granting an exception | 9 Approve (and any step that needs approval) | Built |

## Planned, not created

These are ideas for later. No file exists for them, and each should be written only when its step is built.

| Planned skill | Needs step | Why it waits |
|---|---|---|
| `intake-untrusted-input` | 3 Intake | The step is not built |
| `claim-verification` | 6 Research | The step is not built, and it needs approval for any external connection |
| `bid-pack-review` | 7 Review | The step is not built |

## Rules for every skill

1. Front matter has `name` (equal to the folder), and a `description` that says what the skill does and starts its trigger list with "Use when".
2. No `allowed-tools` line. Nothing is approved in advance; `.claude/settings.json` is the only place permissions live, and `scripts/guard_permissions.py` guards it.
3. The body follows Role, Task, Context, Format, Exclude. The Exclude part always says: synthetic data only, no invented figures.
4. A skill explains and reports. It never approves, pushes, merges, deploys or publishes.
5. Facts a skill states must match the code. Tests check that the violation codes in `staffing-rules-review` equal the codes in `engines/core/staffing/rules.py`.
6. Add the skill to the table above in the same change. `tests/unit/test_skills.py` fails if the table and the folders disagree.

Open this folder when you add or change a skill.
