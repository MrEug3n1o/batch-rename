"""Reverse apply application service."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from renamer.domain.errors import RestoreFailedError
from renamer.domain.plan import PlanEntry
from renamer.infra.filesystem import FilesystemAdapter
from renamer.infra.manifest_store import ManifestStore


@dataclass(frozen=True)
class ReverseSummary:
    manifest_id: str
    restored_count: int
    failures: tuple[str, ...]


class ReverseService:
    def __init__(
        self,
        filesystem: FilesystemAdapter | None = None,
        manifest_store: ManifestStore | None = None,
    ) -> None:
        self._filesystem = filesystem or FilesystemAdapter()
        self._manifest_store = manifest_store or ManifestStore.default()

    def undo(self, manifest_id: str | None = None) -> ReverseSummary:
        resolved_id = manifest_id or self._latest_manifest_id()
        if not resolved_id:
            raise RestoreFailedError("No rename manifest available to undo")

        manifest = self._manifest_store.read(resolved_id)
        if not manifest.folder_path:
            raise RestoreFailedError(
                "Manifest does not record the batch folder — cannot undo safely"
            )
        search_root = Path(manifest.folder_path)

        restored = 0
        failures: list[str] = []
        for entry in reversed(manifest.entries):
            if entry.relative_path:
                rel = Path(entry.relative_path).with_name(entry.new_name)
            else:
                rel = Path(entry.new_name)
            plan_entry = PlanEntry(
                relative_path=rel,
                old_name=entry.new_name,
                new_name=entry.old_name,
            )
            try:
                self._filesystem.rename_entry(search_root, plan_entry)
                restored += 1
            except (FileNotFoundError, OSError) as exc:
                failures.append(f"{entry.new_name}: {exc}")

        if failures and restored == 0:
            raise RestoreFailedError(
                "Could not restore any files from manifest",
                details={"failures": failures},
            )

        return ReverseSummary(
            manifest_id=manifest.manifest_id,
            restored_count=restored,
            failures=tuple(failures),
        )

    def _latest_manifest_id(self) -> str | None:
        root = self._manifest_store.ensure_root()
        manifests = sorted(root.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not manifests:
            return None
        return manifests[0].stem
