# 02 Security and approvals

## Data
Synthetic data only. The record model accepts only `data_origin: synthetic`. Real data needs a new written approval, a separate location outside this repository and a review of `SECURITY.md`.

## Approvals
- An approval is a file a person writes by hand in `docs/approvals/`. See the README there.
- AI review is advice. It is never an approval.
- An approval covers exactly the scope it names. It does not carry over to another action.

## Gates
Statuses: PASS, FAIL, BLOCKED, NOT RUN, NOT APPLICABLE (with a reason). A gate that did not run is never PASS. `scripts/validate.ps1` exits 3 when anything is NOT RUN.

## Actions that need the owner's explicit approval each time
Installers, global settings, hooks, MCP connections, external data transfer, remote Git, repository creation, deployment, publication, release, destructive actions, a licence, a repository description and branch protection.

## Not protected
No sandbox, no client separation, no authentication of an approver. See `SECURITY.md`.
