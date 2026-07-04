"""Filesystem adapter for listing and renaming files."""

from __future__ import annotations

import os
import uuid
from dataclasses import dataclass
from pathlib import Path

from renamer.domain.errors import CollisionError, PathUnreadableError, PermissionDeniedError
from renamer.domain.plan import PlanEntry
from renamer.domain.scope import ScopeOptions, filter_scoped_paths, is_hidden_name


@dataclass(frozen=True)
class RenameOutcome:
    entry: PlanEntry
    status: str
    reason: str | None = None


class FilesystemAdapter:
    """List and rename files on the local filesystem."""

    def list_relative_files(self, root: Path, options: ScopeOptions) -> list[Path]:
        root = root.resolve()
        if not root.is_dir():
            raise PathUnreadableError(f"Cannot read directory: {root}")

        relative_paths: list[Path] = []
        try:
            if options.recursive:
                for dirpath, dirnames, filenames in os.walk(root):
                    dirnames[:] = [
                        d
                        for d in dirnames
                        if options.include_hidden or not is_hidden_name(d)
                    ]
                    for name in filenames:
                        full = Path(dirpath) / name
                        rel = full.relative_to(root)
                        relative_paths.append(rel)
            else:
                for item in root.iterdir():
                    if item.is_file():
                        relative_paths.append(item.relative_to(root))
        except OSError as exc:
            raise PathUnreadableError(f"Cannot read directory: {root}") from exc

        return filter_scoped_paths(relative_paths, options)

    def existing_file_paths(self, root: Path, options: ScopeOptions) -> set[Path]:
        root = root.resolve()
        paths: set[Path] = set()
        for rel in self.list_relative_files(root, options):
            paths.add((root / rel).resolve())
        return paths

    def rename_entry(self, root: Path, entry: PlanEntry) -> None:
        source = (root / entry.relative_path).resolve()
        if not source.is_file():
            raise FileNotFoundError(f"Source file missing: {entry.relative_path}")
        if source.name != entry.old_name:
            raise FileNotFoundError(
                f"Source file name changed: expected {entry.old_name!r}, found {source.name!r}"
            )

        if not os.access(source, os.W_OK):
            raise PermissionDeniedError(
                f"Cannot rename {entry.relative_path}: permission denied",
                details={"path": entry.relative_path.as_posix()},
            )

        destination = source.parent / entry.new_name
        if source == destination:
            return

        self._safe_rename(source, destination)

    def _safe_rename(self, source: Path, destination: Path) -> None:
        if (
            source.name.lower() == destination.name.lower()
            and source.name != destination.name
        ):
            temp = source.parent / f".renamer-tmp-{uuid.uuid4()}{source.suffix}"
            source.rename(temp)
            temp.rename(destination)
            return
        source.rename(destination)

    def apply_plan(self, root: Path, entries: tuple[PlanEntry, ...]) -> list[RenameOutcome]:
        outcomes: list[RenameOutcome] = []
        for entry in entries:
            try:
                self.rename_entry(root, entry)
                outcomes.append(RenameOutcome(entry=entry, status="renamed"))
            except PermissionDeniedError as exc:
                outcomes.append(
                    RenameOutcome(entry=entry, status="skipped", reason=exc.message)
                )
            except FileExistsError as exc:
                raise CollisionError(
                    f"A file named {entry.new_name!r} already exists on disk",
                    details={"target": entry.new_name, "path": entry.relative_path.as_posix()},
                ) from exc
        return outcomes
