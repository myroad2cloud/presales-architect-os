"""Command-line verbs behind the slash commands in .claude/commands.

    python -m engines.cli check FILE.json [--save-as ENGAGEMENT --reason "..."]
    python -m engines.cli status [--id ENGAGEMENT]

`check` reads a staffing plan, validates the record and the staffing hard constraints, and prints PASS or FAIL with
every violation. With --save-as it writes a new version through EngagementStore, only when there are no violations.
`status` prints the 10 workflow steps with their build status and, for an engagement, which steps have data.
A verb never approves, pushes or publishes anything. A person decides. Synthetic data only.
"""

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from engines.core.model import StaffingPlan
from engines.core.staffing import validate
from engines.core.storage import EngagementStore, StoreError
from engines.core.workflow import STATUS_LABEL, load_routes, load_steps

REPO_ROOT = Path(__file__).resolve().parents[1]
ENGAGEMENTS = REPO_ROOT / "engagements"
MAX_BYTES = 1_000_000
VERBS = ("check", "status")


def load_plan(path: Path) -> StaffingPlan:
    if path.suffix.lower() != ".json":
        raise ValueError("only .json files are read")
    if not path.is_file():
        raise ValueError(f"file not found: {path}")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("file is larger than 1 MB")
    return StaffingPlan.model_validate_json(path.read_text(encoding="utf-8"))


def check(args: argparse.Namespace) -> int:
    try:
        plan = load_plan(Path(args.file))
    except (ValueError, ValidationError) as exc:
        print(f"FAIL  record: {exc}")
        return 1
    violations = validate(plan)
    for violation in violations:
        print(f"FAIL  {violation}")
    if violations:
        print(f"{len(violations)} violation(s) in {len(plan.positions)} positions. Nothing was saved.")
        return 1
    print(f"PASS  {len(plan.positions)} positions over {plan.weeks} weeks satisfy the staffing rules.")
    if args.save_as:
        try:
            number = EngagementStore(ENGAGEMENTS, args.save_as).save(plan, args.reason or "")
        except StoreError as exc:
            print(f"FAIL  save: {exc}")
            return 1
        print(f"Saved version {number} of '{args.save_as}'. This is a draft, not an approval.")
    return 0


def has_data(root: Path, folder: str | None) -> bool:
    if not folder:
        return False
    path = root / folder
    return path.is_file() or (path.is_dir() and any(path.iterdir()))


def status(args: argparse.Namespace) -> int:
    """Read-only: list the steps, what is built, and (with --id) which steps have data."""
    routes = load_routes()
    ready = [r["command"] for r in routes if r["status"] == "implemented"]
    root = None
    if args.id:
        try:
            store = EngagementStore(ENGAGEMENTS, args.id)
        except StoreError as exc:
            print(f"FAIL  {exc}")
            return 1
        root = ENGAGEMENTS / args.id
        if not root.is_dir():
            print(
                f"FAIL  engagement '{args.id}' does not exist yet. Save a plan first: /check FILE --save-as {args.id}"
            )
            return 1
    print(f"Commands you can run now: {', '.join(ready)}")
    print("")
    print(f" #  {'Step':<13} {'Build status':<13} {'Who acts':<31} {'Data' if root else ''}")
    for s in load_steps():
        data = ("yes" if has_data(root, s["folder"]) else "no") if root else ""
        print(f"{s['id']:>2}  {s['name']:<13} {STATUS_LABEL[s['status']]:<13} {s['actor']:<31} {data}")
    if root:
        problems = store.verify()
        print("")
        print(f"Saved versions: {store.count()}. Version chain: {'FAIL' if problems else 'PASS'}.")
        for problem in problems:
            print(f"FAIL  {problem}")
        if problems:
            return 1
    unbuilt = next((s for s in load_steps() if s["status"] in ("proposed", "partial")), None)
    if unbuilt:
        print(f"\nNext step to build: {unbuilt['id']} {unbuilt['name']} ({STATUS_LABEL[unbuilt['status']].lower()}).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="engines.cli", description=__doc__.splitlines()[0])
    verbs = parser.add_subparsers(dest="verb", required=True)
    two = verbs.add_parser("status", help="show the workflow steps and what is built")
    two.add_argument("--id", metavar="ENGAGEMENT")
    two.set_defaults(run=status)
    one = verbs.add_parser("check", help="validate a staffing plan file")
    one.add_argument("file")
    one.add_argument("--save-as", metavar="ENGAGEMENT")
    one.add_argument("--reason")
    one.set_defaults(run=check)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
