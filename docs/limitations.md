# Known limitations (release 0.1.1)

- Two commands exist: `/check` (the staffing check, part of step 5) and `/status`. Steps 1, 3, 4, 6, 7, 8 and 10 are stubs marked Not built; cost, scheduling, scenarios, bid pack and export do not exist.
- Step 4 (Design) has no command and no decision on whether it becomes a command or a web page.
- The engagement folder layout in `docs/WORKFLOW.md` is a design. Only `versions/` is written today.
- The split rule compares role names only. It does not yet compare tower or skill sets, and it has no exception path: a plan that needs an exception is refused.
- Slots are weekly. There is no calendar, holiday or leave model.
- No named people: availability across engagements is not checked.
- Storage assumes a local NTFS folder with hard-link support. Network and cloud-synced folders are untested. Concurrent writers are not load-tested.
- Hash-chained versions detect accidental change, not a person who rewrites every file and every hash.
- Approval records are plain files. Nothing authenticates the approver, and no code checks that an approval record exists.
- The guards catch accidents and casual attempts. A determined author can edit a guard and its allowlist in one diff. Branch protection and human review are the real backstop, and branch protection is not set up.
- `requirements.lock` was generated offline from the local uv package cache. It has not been installed from, and the CI install step has not run. Local gates used a junction `.venv` that points at another project's environment, not an environment built from this lock.
- The dependency audit has not been run (NOT RUN), so `scripts/validate.ps1` ends with "not a release pass".
- Nothing has been independently reviewed. No Windows-only or Linux-only behaviour was compared beyond the guards running in CI.
- No licence is chosen, so reuse is not permitted.
