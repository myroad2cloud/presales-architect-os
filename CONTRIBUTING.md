# Contributing

## The rules that matter

1. Synthetic data only. No customer, employer or personal data.
2. Code calculates and validates. The assistant reports; a person decides.
3. Never relax a staffing rule to make a plan pass.
4. Never create or imply an approval. Approvals are records a person writes by hand.
5. Remote Git, repository creation, deployment and publication need the owner's explicit approval each time.

## Making a change

1. Branch from `main`. One change per branch.
2. Write or update the tests first. Each test starts with a `Failure this prevents:` line.
3. Run `pwsh scripts/validate.ps1`. Report the result as it prints, including NOT RUN.
4. Update `CHANGELOG.md` and `docs/limitations.md` in the same change.
5. Open a draft pull request. Merge with a merge commit after CI passes and the owner agrees. Delete the branch after the merge.

## What CI covers, and what it does not

CI runs the guards, lint, format check, the secrets scan and the unit tests. It makes no network requests beyond installing packages and uses no secrets. It is not the release gate: the dependency audit and anything that needs a browser or Office need `pwsh scripts/validate.ps1`. A pull request can edit the workflow itself, so branch protection with required checks and human review of workflow and settings diffs are the real backstop.

## Guards you may trip

- `lint_commands.py`: command files must follow the template and may run only project entry points.
- `guard_permissions.py`: `.claude/settings.json` must equal the allowlists in the script. Change both in the same diff.
- `guard_gitignore.py`: required ignore rules stay; no new `!negation` unless listed in the script.
- `scan_secrets.py`: new findings need a person's review before they enter `.secrets.baseline`.

## The bar for new commands

A new slash command needs: a verb in `engines/cli.py` with tests, a command file that passes the lint, an entry in `config/workflows/routing.yaml` that names its workflow `step`, an updated step status in `config/workflows/workflow.yaml` and in `engines/stages/<step>/README.md`, a regenerated `docs/WORKFLOW.md` (`python -m engines.core.validation --export-workflow`), a mention in the README, and a line in `docs/limitations.md` about what it does not do. A command never pushes, merges, deploys or approves.

## What gets declined

- Anything that needs real customer, employer or personal data.
- Changes that relax a staffing rule or hide idle time.
- Pre-approved tool permissions, hooks or MCP connections without a guard and an approval record.
- Claims about accuracy, savings or approval that no test or record supports.
- Large copied code or text from other projects without a licence and credit.

## Style

Plain sentences. Short paragraphs. Python formatted with `ruff format`, lines up to 120 characters. Commit messages say what changed and why.
