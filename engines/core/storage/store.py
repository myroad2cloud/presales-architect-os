"""Immutable, hash-chained versions of one engagement. The only way to write canonical data.

Each version is a file `versions/v0001.json`. It holds the plan, the reason, the hash of the previous version and its
own hash. A version is never overwritten: it is created with a hard link, which fails if the name exists. `verify`
walks the chain and reports any file that changed. This protects against accidental change, not against a person who
can rewrite every file. Never edit these files by hand.
"""

import hashlib
import json
import os
import re
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from engines.core.model import StaffingPlan

ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{1,39}$")
GENESIS = "0" * 64


class StoreError(Exception):
    pass


def _digest(body: dict) -> str:
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


class EngagementStore:
    def __init__(self, root: Path, engagement_id: str):
        if not ID_PATTERN.match(engagement_id):
            raise StoreError("engagement id must be 2 to 40 characters of a-z, 0-9 and hyphen")
        self.directory = Path(root) / engagement_id / "versions"

    def _files(self) -> list[Path]:
        return sorted(self.directory.glob("v[0-9][0-9][0-9][0-9].json")) if self.directory.is_dir() else []

    def _read(self, path: Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8"))

    def count(self) -> int:
        """How many versions are saved."""
        return len(self._files())

    def save(self, plan: StaffingPlan, reason: str) -> int:
        """Write the next version and return its number. Refuses an empty reason."""
        if not reason.strip():
            raise StoreError("a reason is required")
        self.directory.mkdir(parents=True, exist_ok=True)
        files = self._files()
        number = len(files) + 1
        parent = self._read(files[-1])["hash"] if files else GENESIS
        body = {
            "version": number,
            "parent_hash": parent,
            "reason": reason.strip(),
            "created": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "plan": plan.model_dump(mode="json"),
        }
        record = {**body, "hash": _digest(body)}
        final = self.directory / f"v{number:04d}.json"
        with tempfile.NamedTemporaryFile("w", dir=self.directory, suffix=".tmp", delete=False, encoding="utf-8") as tmp:
            json.dump(record, tmp, indent=2, sort_keys=True)
            tmp.write("\n")
            temp_name = tmp.name
        try:
            os.link(temp_name, final)  # fails if the version already exists: no overwrite
        except FileExistsError as exc:
            raise StoreError(f"version {number} already exists") from exc
        finally:
            os.unlink(temp_name)
        return number

    def load(self, version: int | None = None) -> StaffingPlan:
        files = self._files()
        if not files:
            raise StoreError("no versions saved")
        path = files[-1] if version is None else self.directory / f"v{version:04d}.json"
        if not path.is_file():
            raise StoreError(f"version {version} not found")
        return StaffingPlan.model_validate(self._read(path)["plan"])

    def verify(self) -> list[str]:
        """Return a list of problems; empty means the chain is intact."""
        problems = []
        parent = GENESIS
        for index, path in enumerate(self._files(), start=1):
            record = self._read(path)
            claimed = record.pop("hash", "")
            if record.get("version") != index:
                problems.append(f"{path.name}: version number does not match its position")
            if record.get("parent_hash") != parent:
                problems.append(f"{path.name}: parent hash does not match the previous version")
            if _digest(record) != claimed:
                problems.append(f"{path.name}: content does not match its hash")
            parent = claimed
        return problems
