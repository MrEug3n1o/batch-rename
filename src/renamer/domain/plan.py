"""RenamePlan builder with collision detection."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from renamer.domain.errors import CollisionError, InvalidPathError
from renamer.domain.rules.base import RenameRule


@dataclass(frozen=True)
class PlanEntry:
    relative_path: Path
    old_name: str
    new_name: str

    def to_dict(self) -> dict[str, str]:
        return {
            "relative_path": self.relative_path.as_posix(),
            "old_name": self.old_name,
            "new_name": self.new_name,
        }


@dataclass(frozen=True)
class RenamePlan:
    root: Path
    entries: tuple[PlanEntry, ...]
    fingerprint: str

    @property
    def matched_count(self) -> int:
        return len(self.entries)


def compute_fingerprint(entries: tuple[PlanEntry, ...]) -> str:
    payload = json.dumps([entry.to_dict() for entry in entries], sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def validate_new_name(new_name: str) -> None:
    """Ensure proposed names stay within a single directory entry."""
    if not new_name or new_name in {".", ".."}:
        raise InvalidPathError(f"Proposed name is invalid: {new_name!r}")
    if "/" in new_name or "\\" in new_name or ".." in new_name:
        raise InvalidPathError(
            f"Proposed name must be a single filename, not a path: {new_name!r}"
        )


def validate_apply_collisions(root: Path, entries: tuple[PlanEntry, ...]) -> None:
    """Re-check collisions at apply time against current disk state."""
    root = root.resolve()
    source_paths = {(root / entry.relative_path).resolve() for entry in entries}
    target_keys: dict[tuple[Path, str], list[Path]] = {}

    for entry in entries:
        parent = (root / entry.relative_path).parent
        key = (parent, entry.new_name)
        target_keys.setdefault(key, []).append(entry.relative_path)

    for (parent, new_name), sources in target_keys.items():
        if len(sources) > 1:
            raise CollisionError(
                f"Two files would be renamed to the same name: {new_name}",
                details={
                    "target": new_name,
                    "sources": [rel.as_posix() for rel in sources],
                },
            )

        target_path = (parent / new_name).resolve()
        if target_path.exists() and target_path not in source_paths:
            raise CollisionError(
                f"A file named {new_name!r} already exists on disk",
                details={"target": new_name, "path": target_path.as_posix()},
            )


def build_rename_plan(
    root: Path,
    relative_paths: list[Path],
    rule: RenameRule,
    *,
    existing_paths: set[Path] | None = None,
) -> RenamePlan:
    """Build an immutable rename plan; abort the whole batch on collision."""
    root = root.resolve()
    existing = existing_paths if existing_paths is not None else set()
    source_paths = {root / rel for rel in relative_paths}

    entries: list[PlanEntry] = []
    target_keys: dict[tuple[Path, str], list[Path]] = {}

    for index, rel in enumerate(relative_paths, start=1):
        old_name = rel.name
        new_name = rule.apply(old_name, index=index)
        validate_new_name(new_name)
        if old_name == new_name:
            continue

        entry = PlanEntry(relative_path=rel, old_name=old_name, new_name=new_name)
        entries.append(entry)

        parent = (root / rel).parent
        key = (parent, new_name)
        target_keys.setdefault(key, []).append(rel)

    for (parent, new_name), sources in target_keys.items():
        if len(sources) > 1:
            raise CollisionError(
                f"Two files would be renamed to the same name: {new_name}",
                details={
                    "target": new_name,
                    "sources": [rel.as_posix() for rel in sources],
                },
            )

        target_path = parent / new_name
        if target_path in existing and target_path not in source_paths:
            raise CollisionError(
                f"A file named {new_name!r} already exists on disk",
                details={"target": new_name, "path": target_path.as_posix()},
            )

    frozen = tuple(entries)
    return RenamePlan(
        root=root,
        entries=frozen,
        fingerprint=compute_fingerprint(frozen),
    )
