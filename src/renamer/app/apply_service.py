"""Apply batch rename application service."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from renamer.domain.errors import PreviewStaleError, SnapshotRequiredError
from renamer.domain.plan import RenamePlan, validate_apply_collisions
from renamer.infra.filesystem import FilesystemAdapter
from renamer.infra.manifest_store import (
    ManifestEntry,
    ManifestStore,
    RenameManifest,
    new_manifest_id,
    utc_now_iso,
)
from renamer.infra.preview_store import PreviewSnapshot, PreviewStore


@dataclass(frozen=True)
class ApplySummary:
    snapshot_id: str
    manifest_id: str
    renamed: tuple[dict[str, str], ...]
    skipped: tuple[dict[str, str], ...]
    blocked: tuple[dict[str, str], ...]


class ApplyService:
    def __init__(
        self,
        filesystem: FilesystemAdapter | None = None,
        preview_store: PreviewStore | None = None,
        manifest_store: ManifestStore | None = None,
    ) -> None:
        self._filesystem = filesystem or FilesystemAdapter()
        self._preview_store = preview_store or PreviewStore.default()
        self._manifest_store = manifest_store or ManifestStore.default()

    def apply(self, snapshot_id: str | None = None) -> ApplySummary:
        resolved_id = snapshot_id or self._preview_store.latest_snapshot_id()
        if not resolved_id:
            raise SnapshotRequiredError(
                "No preview snapshot available — run preview before apply"
            )

        snapshot = self._preview_store.read(resolved_id)
        self._validate_freshness(snapshot)

        root = Path(snapshot.folder_path)
        plan = RenamePlan(
            root=root,
            entries=snapshot.entries,
            fingerprint=snapshot.plan_fingerprint,
        )
        validate_apply_collisions(root, plan.entries)

        outcomes = self._filesystem.apply_plan(root, plan.entries)
        renamed: list[dict[str, str]] = []
        skipped: list[dict[str, str]] = []
        blocked: list[dict[str, str]] = []

        for outcome in outcomes:
            payload = {
                "relative_path": outcome.entry.relative_path.as_posix(),
                "old_name": outcome.entry.old_name,
                "new_name": outcome.entry.new_name,
            }
            if outcome.status == "renamed":
                renamed.append(payload)
            elif outcome.status == "skipped":
                skipped.append({**payload, "reason": outcome.reason or "skipped"})
            else:
                blocked.append({**payload, "reason": outcome.reason or "blocked"})

        manifest_id = new_manifest_id()
        if renamed:
            manifest = RenameManifest(
                manifest_id=manifest_id,
                created_at=utc_now_iso(),
                folder_path=str(root),
                entries=tuple(
                    ManifestEntry(
                        old_name=item["old_name"],
                        new_name=item["new_name"],
                        relative_path=item["relative_path"],
                    )
                    for item in renamed
                ),
            )
            self._manifest_store.write(manifest)
        else:
            manifest_id = ""

        return ApplySummary(
            snapshot_id=snapshot.snapshot_id,
            manifest_id=manifest_id,
            renamed=tuple(renamed),
            skipped=tuple(skipped),
            blocked=tuple(blocked),
        )

    def _validate_freshness(self, snapshot: PreviewSnapshot) -> None:
        root = Path(snapshot.folder_path)
        stale: list[str] = []
        for entry in snapshot.entries:
            path = root / entry.relative_path
            if not path.is_file():
                stale.append(entry.relative_path.as_posix())
                continue
            if path.name != entry.old_name:
                stale.append(entry.relative_path.as_posix())

        if stale:
            raise PreviewStaleError(
                "Preview is no longer valid — regenerate preview before applying",
                details={"stale_paths": stale},
            )
