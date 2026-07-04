"""JSON manifest persistence for reverse apply."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from renamer.domain.errors import (
    ManifestInvalidError,
    ManifestNotFoundError,
    ManifestPathError,
)

MANIFEST_SCHEMA_VERSION = 1
DEFAULT_MANIFEST_ROOT = Path.home() / ".renamer" / "manifests"


@dataclass(frozen=True)
class ManifestEntry:
    old_name: str
    new_name: str
    relative_path: str = ""

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"old_name": self.old_name, "new_name": self.new_name}
        if self.relative_path:
            data["relative_path"] = self.relative_path
        return data


@dataclass(frozen=True)
class RenameManifest:
    manifest_id: str
    created_at: str
    entries: tuple[ManifestEntry, ...]
    folder_path: str = ""

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "schema_version": MANIFEST_SCHEMA_VERSION,
            "manifest_id": self.manifest_id,
            "created_at": self.created_at,
            "entries": [entry.to_dict() for entry in self.entries],
        }
        if self.folder_path:
            data["folder_path"] = self.folder_path
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RenameManifest:
        schema_version = data.get("schema_version")
        if schema_version != MANIFEST_SCHEMA_VERSION:
            raise ManifestInvalidError(f"Unsupported manifest schema version: {schema_version!r}")

        try:
            manifest_id = data["manifest_id"]
            created_at = data["created_at"]
            raw_entries = data["entries"]
        except KeyError as exc:
            raise ManifestInvalidError(f"Manifest is missing required field: {exc}") from exc

        if not isinstance(raw_entries, list):
            raise ManifestInvalidError("Manifest entries must be a list")

        try:
            entries = tuple(
                ManifestEntry(
                    old_name=item["old_name"],
                    new_name=item["new_name"],
                    relative_path=item.get("relative_path", ""),
                )
                for item in raw_entries
            )
        except (KeyError, TypeError) as exc:
            raise ManifestInvalidError("Manifest entry is malformed") from exc

        return cls(
            manifest_id=manifest_id,
            created_at=created_at,
            entries=entries,
            folder_path=data.get("folder_path", ""),
        )


class ManifestStore:
    """Read and write rename manifests as JSON files."""

    def __init__(self, root: Path | None = None) -> None:
        self._root = root if root is not None else DEFAULT_MANIFEST_ROOT

    @property
    def root(self) -> Path:
        return self._root

    @classmethod
    def default(cls) -> ManifestStore:
        return cls(DEFAULT_MANIFEST_ROOT)

    def ensure_root(self) -> Path:
        self._root.mkdir(parents=True, exist_ok=True)
        return self._root

    def _manifest_path(self, manifest_id: str) -> Path:
        if not manifest_id or "/" in manifest_id or "\\" in manifest_id or ".." in manifest_id:
            raise ManifestPathError(f"Invalid manifest id: {manifest_id!r}")

        root = self.ensure_root().resolve()
        path = (root / f"{manifest_id}.json").resolve()
        if not path.is_relative_to(root):
            raise ManifestPathError(f"Manifest id escapes store root: {manifest_id!r}")
        return path

    def write(self, manifest: RenameManifest) -> Path:
        path = self._manifest_path(manifest.manifest_id)
        path.write_text(json.dumps(manifest.to_dict(), indent=2), encoding="utf-8")
        return path

    def read(self, manifest_id: str) -> RenameManifest:
        path = self._manifest_path(manifest_id)
        if not path.is_file():
            raise ManifestNotFoundError(f"Manifest not found: {manifest_id}")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ManifestInvalidError("Manifest file is not valid JSON") from exc
        if not isinstance(data, dict):
            raise ManifestInvalidError("Manifest file must contain a JSON object")
        return RenameManifest.from_dict(data)


def new_manifest_id() -> str:
    return str(uuid.uuid4())


def utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()
