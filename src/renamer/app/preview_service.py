"""Preview batch rename application service."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from renamer.domain.errors import InvalidPathError, NoMatchesInfo
from renamer.domain.plan import RenamePlan, build_rename_plan
from renamer.domain.rules.base import RenameRule
from renamer.domain.scope import ScopeOptions
from renamer.infra.filesystem import FilesystemAdapter
from renamer.infra.preview_store import PreviewSnapshot, PreviewStore, new_snapshot_id, utc_now_iso


@dataclass(frozen=True)
class PreviewResult:
    snapshot_id: str
    matched_count: int
    entries: tuple[dict[str, str], ...]


class PreviewService:
    def __init__(
        self,
        filesystem: FilesystemAdapter | None = None,
        preview_store: PreviewStore | None = None,
    ) -> None:
        self._filesystem = filesystem or FilesystemAdapter()
        self._preview_store = preview_store or PreviewStore.default()

    def preview(
        self,
        path: Path,
        rule: RenameRule,
        *,
        recursive: bool = True,
        include_hidden: bool = False,
        rules_meta: dict[str, Any] | None = None,
    ) -> PreviewResult:
        root = self._resolve_root(path)
        options = ScopeOptions(recursive=recursive, include_hidden=include_hidden)
        relative_paths = self._filesystem.list_relative_files(root, options)

        if not relative_paths:
            raise NoMatchesInfo(
                "No files matched the rename rule in the selected folder",
                details={"path": str(root)},
            )

        existing = self._filesystem.existing_file_paths(root, options)
        plan = build_rename_plan(root, relative_paths, rule, existing_paths=existing)

        if plan.matched_count == 0:
            raise NoMatchesInfo(
                "No files matched the rename rule in the selected folder",
                details={"path": str(root)},
            )

        snapshot_id = new_snapshot_id()
        snapshot = PreviewSnapshot.from_plan(
            plan,
            snapshot_id=snapshot_id,
            created_at=utc_now_iso(),
            recursive=recursive,
            include_hidden=include_hidden,
            rules=rules_meta or {},
        )
        self._preview_store.write(snapshot)

        return PreviewResult(
            snapshot_id=snapshot_id,
            matched_count=plan.matched_count,
            entries=tuple(entry.to_dict() for entry in plan.entries),
        )

    def build_plan_only(
        self,
        path: Path,
        rule: RenameRule,
        *,
        recursive: bool = True,
        include_hidden: bool = False,
    ) -> RenamePlan:
        root = self._resolve_root(path)
        options = ScopeOptions(recursive=recursive, include_hidden=include_hidden)
        relative_paths = self._filesystem.list_relative_files(root, options)
        existing = self._filesystem.existing_file_paths(root, options)
        return build_rename_plan(root, relative_paths, rule, existing_paths=existing)

    @staticmethod
    def _resolve_root(path: Path) -> Path:
        try:
            resolved = path.expanduser().resolve()
        except OSError as exc:
            raise InvalidPathError(f"Invalid path: {path}") from exc
        if not resolved.is_dir():
            raise InvalidPathError(f"Not a directory: {path}")
        return resolved
