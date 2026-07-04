"""JSON preview snapshot persistence."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from renamer.domain.errors import SnapshotInvalidError, SnapshotNotFoundError, SnapshotPathError
from renamer.domain.plan import PlanEntry, RenamePlan

PREVIEW_SCHEMA_VERSION = 1
DEFAULT_PREVIEW_ROOT = Path.home() / ".renamer" / "previews"


@dataclass(frozen=True)
class PreviewSnapshot:
    snapshot_id: str
    created_at: str
    folder_path: str
    recursive: bool
    include_hidden: bool
    rules: dict[str, Any]
    plan_fingerprint: str
    entries: tuple[PlanEntry, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": PREVIEW_SCHEMA_VERSION,
            "snapshot_id": self.snapshot_id,
            "created_at": self.created_at,
            "folder_path": self.folder_path,
            "recursive": self.recursive,
            "include_hidden": self.include_hidden,
            "rules": self.rules,
            "plan_fingerprint": self.plan_fingerprint,
            "entries": [entry.to_dict() for entry in self.entries],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PreviewSnapshot:
        schema_version = data.get("schema_version")
        if schema_version != PREVIEW_SCHEMA_VERSION:
            raise SnapshotInvalidError(
                f"Unsupported preview schema version: {schema_version!r}"
            )

        try:
            snapshot_id = data["snapshot_id"]
            created_at = data["created_at"]
            folder_path = data["folder_path"]
            recursive = data["recursive"]
            include_hidden = data["include_hidden"]
            rules = data["rules"]
            plan_fingerprint = data["plan_fingerprint"]
            raw_entries = data["entries"]
        except KeyError as exc:
            raise SnapshotInvalidError(
                f"Preview snapshot is missing required field: {exc}"
            ) from exc

        if not isinstance(raw_entries, list):
            raise SnapshotInvalidError("Preview entries must be a list")

        try:
            entries = tuple(
                PlanEntry(
                    relative_path=Path(item["relative_path"]),
                    old_name=item["old_name"],
                    new_name=item["new_name"],
                )
                for item in raw_entries
            )
        except (KeyError, TypeError) as exc:
            raise SnapshotInvalidError("Preview entry is malformed") from exc

        return cls(
            snapshot_id=snapshot_id,
            created_at=created_at,
            folder_path=folder_path,
            recursive=recursive,
            include_hidden=include_hidden,
            rules=rules,
            plan_fingerprint=plan_fingerprint,
            entries=entries,
        )

    @classmethod
    def from_plan(
        cls,
        plan: RenamePlan,
        *,
        snapshot_id: str,
        created_at: str,
        recursive: bool,
        include_hidden: bool,
        rules: dict[str, Any],
    ) -> PreviewSnapshot:
        return cls(
            snapshot_id=snapshot_id,
            created_at=created_at,
            folder_path=str(plan.root),
            recursive=recursive,
            include_hidden=include_hidden,
            rules=rules,
            plan_fingerprint=plan.fingerprint,
            entries=plan.entries,
        )


class PreviewStore:
    """Read and write preview snapshots as JSON files."""

    def __init__(self, root: Path | None = None) -> None:
        self._root = root if root is not None else DEFAULT_PREVIEW_ROOT

    @property
    def root(self) -> Path:
        return self._root

    @classmethod
    def default(cls) -> PreviewStore:
        return cls(DEFAULT_PREVIEW_ROOT)

    def ensure_root(self) -> Path:
        self._root.mkdir(parents=True, exist_ok=True)
        return self._root

    def _snapshot_path(self, snapshot_id: str) -> Path:
        if not snapshot_id or "/" in snapshot_id or "\\" in snapshot_id or ".." in snapshot_id:
            raise SnapshotPathError(f"Invalid snapshot id: {snapshot_id!r}")

        root = self.ensure_root().resolve()
        path = (root / f"{snapshot_id}.json").resolve()
        if not path.is_relative_to(root):
            raise SnapshotPathError(f"Snapshot id escapes store root: {snapshot_id!r}")
        return path

    def write(self, snapshot: PreviewSnapshot) -> Path:
        path = self._snapshot_path(snapshot.snapshot_id)
        path.write_text(json.dumps(snapshot.to_dict(), indent=2), encoding="utf-8")
        return path

    def read(self, snapshot_id: str) -> PreviewSnapshot:
        path = self._snapshot_path(snapshot_id)
        if not path.is_file():
            raise SnapshotNotFoundError(f"Preview snapshot not found: {snapshot_id}")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise SnapshotInvalidError("Preview snapshot file is not valid JSON") from exc
        if not isinstance(data, dict):
            raise SnapshotInvalidError("Preview snapshot file must contain a JSON object")
        return PreviewSnapshot.from_dict(data)

    def latest_snapshot_id(self) -> str | None:
        root = self.ensure_root()
        snapshots = sorted(root.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not snapshots:
            return None
        return snapshots[0].stem


def new_snapshot_id() -> str:
    return str(uuid.uuid4())


def utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()
