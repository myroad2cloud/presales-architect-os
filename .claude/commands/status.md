---
description: Show the 10 workflow steps, what is built, and which steps have data for an engagement
argument-hint: "[--id ENGAGEMENT]"
---

# /status

Show where the workflow stands. The code reads the config and the engagement folder; this command only starts it and reports.

## Who it is for
Anyone who wants to know which step comes next, which commands exist and what is built.

## Reads
- `config/workflows/workflow.yaml` and `config/workflows/routing.yaml`.
- With `--id`, the folders of that one local engagement and its version chain.

## Writes
- Nothing.

## Steps
1. Read `$ARGUMENTS`. Without `--id` the command shows the steps only.
2. Run the entry point below and wait for it to finish.
3. Report the table exactly as printed. Say which commands can be run now and which steps are not built.
4. Name the step the program lists as next to build. Do not offer to build it.

## Calls
```
.venv\Scripts\python.exe -m engines.cli status
```

## Stop
Stop after reporting one run. Do not create an engagement, save a plan or change a status to make the table look further along.

## A person decides
Which step to build next, and whether a step counts as done. The table shows facts about files, not an acceptance.
