"""The `workspace` gate.

    python -m engines.core.validation                   check the workspace
    python -m engines.core.validation --export-schemas  rewrite config/schemas after a model change
    python -m engines.core.validation --export-workflow rewrite the table in docs/WORKFLOW.md from the config

Checks: the exported JSON Schema matches the model; routing.yaml and workflow.yaml are well formed; every implemented
command has a file and every command file is implemented; every command calls a verb that exists; each workflow step
has a stage folder with a README whose Status line matches the config; step status agrees with its commands;
docs/WORKFLOW.md shows the generated table; the synthetic fixture is a valid plan that satisfies the staffing rules.
"""

import json
import re
import sys
from pathlib import Path

import yaml

from engines.cli import VERBS, load_plan
from engines.core.model import StaffingPlan
from engines.core.staffing import validate
from engines.core.workflow import ACTORS, END, ROUTING, START, STATUS_LABEL, STATUSES, block, load_routes, load_steps

REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMA = REPO_ROOT / "config" / "schemas" / "staffing-plan.schema.json"
COMMANDS = REPO_ROOT / ".claude" / "commands"
FIXTURE = REPO_ROOT / "fixtures" / "synthetic-plan.json"
WORKFLOW_DOC = REPO_ROOT / "docs" / "WORKFLOW.md"
ROUTE_STATUSES = {"implemented", "proposed"}


def schema_text() -> str:
    return json.dumps(StaffingPlan.model_json_schema(), indent=2, sort_keys=True) + "\n"


def check_schema() -> list[str]:
    if not SCHEMA.is_file():
        return ["config/schemas/staffing-plan.schema.json is missing; run with --export-schemas"]
    if SCHEMA.read_text(encoding="utf-8") != schema_text():
        return ["the exported schema is out of date; run python -m engines.core.validation --export-schemas"]
    return []


def check_routing() -> list[str]:
    problems = []
    routes = yaml.safe_load(ROUTING.read_text(encoding="utf-8")).get("routes", [])
    implemented = set()
    for route in routes:
        name = str(route.get("command", ""))
        valid = name.startswith("/") and route.get("status") in ROUTE_STATUSES and isinstance(route.get("step"), int)
        if not valid:
            problems.append(f"routing.yaml: bad entry {route!r}")
        elif route["status"] == "implemented":
            implemented.add(name.lstrip("/"))
    files = {p.stem for p in COMMANDS.glob("*.md")}
    for name in sorted(implemented - files):
        problems.append(f"routing.yaml says /{name} is implemented but .claude/commands/{name}.md is missing")
    for name in sorted(files - implemented):
        problems.append(f".claude/commands/{name}.md exists but routing.yaml does not mark /{name} implemented")
    for path in COMMANDS.glob("*.md"):
        for verb in re.findall(r"engines\.cli (\w+)", path.read_text(encoding="utf-8")):
            if verb not in VERBS:
                problems.append(f"{path.name} calls a verb that does not exist: {verb}")
    return problems


def check_workflow() -> list[str]:
    problems = []
    steps, routes = load_steps(), load_routes()
    if [s.get("id") for s in steps] != list(range(1, len(steps) + 1)):
        problems.append("workflow.yaml: step ids must run 1, 2, 3 ... in order")
    step_ids = {s["id"] for s in steps}
    for route in routes:
        if route["step"] != 0 and route["step"] not in step_ids:
            problems.append(f"routing.yaml: {route['command']} names step {route['step']}, which does not exist")
    for s in steps:
        label = f"workflow.yaml step {s['id']} ({s['name']})"
        if s.get("status") not in STATUSES:
            problems.append(f"{label}: status must be one of {', '.join(STATUSES)}")
            continue
        if s.get("actor") not in ACTORS:
            problems.append(f"{label}: actor must be one of {', '.join(ACTORS)}")
        mine = [r for r in routes if r["step"] == s["id"]]
        built = [r for r in mine if r["status"] == "implemented"]
        if built and s["status"] not in ("built", "partial"):
            problems.append(f"{label}: has an implemented command, so its status cannot be {s['status']}")
        if not built and s["status"] in ("built", "partial"):
            problems.append(f"{label}: is {s['status']} but no command for it is implemented")
        if s["status"] == "built" and any(r["status"] != "implemented" for r in mine):
            problems.append(f"{label}: is built but a command for it is still proposed")
        if s["code"]:
            readme = REPO_ROOT / s["code"] / "README.md"
            if not readme.is_file():
                problems.append(f"{label}: {s['code']}/README.md is missing")
            elif f"Status: {STATUS_LABEL[s['status']]}" not in readme.read_text(encoding="utf-8"):
                problems.append(f"{label}: {s['code']}/README.md must say 'Status: {STATUS_LABEL[s['status']]}'")
    return problems


def check_workflow_doc() -> list[str]:
    if not WORKFLOW_DOC.is_file():
        return ["docs/WORKFLOW.md is missing"]
    text = WORKFLOW_DOC.read_text(encoding="utf-8")
    if START not in text or END not in text:
        return ["docs/WORKFLOW.md has no generated table markers"]
    current = text[text.index(START) : text.index(END) + len(END)]
    if current != block():
        return ["docs/WORKFLOW.md table is out of date; run python -m engines.core.validation --export-workflow"]
    return []


def check_fixture() -> list[str]:
    try:
        plan = load_plan(FIXTURE)
    except Exception as exc:  # report any failure as a problem
        return [f"fixtures/synthetic-plan.json is not a valid plan: {exc}"]
    return [f"fixtures/synthetic-plan.json breaks a rule: {v}" for v in validate(plan)]


def export_workflow() -> None:
    text = WORKFLOW_DOC.read_text(encoding="utf-8")
    current = text[text.index(START) : text.index(END) + len(END)]
    WORKFLOW_DOC.write_text(text.replace(current, block()), encoding="utf-8", newline="\n")
    print("wrote docs/WORKFLOW.md table")


def main(argv: list[str]) -> int:
    if "--export-schemas" in argv:
        SCHEMA.write_text(schema_text(), encoding="utf-8")
        print(f"wrote {SCHEMA.relative_to(REPO_ROOT)}")
        return 0
    if "--export-workflow" in argv:
        export_workflow()
        return 0
    problems = check_schema() + check_routing() + check_workflow() + check_workflow_doc() + check_fixture()
    for problem in problems:
        print(f"FAIL  {problem}")
    print("workspace: " + ("FAIL" if problems else "PASS"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
