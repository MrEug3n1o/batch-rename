"""Tests for preview snapshot store."""

import json
from pathlib import Path

import pytest

from renamer.domain.errors import SnapshotInvalidError, SnapshotNotFoundError, SnapshotPathError
from renamer.domain.plan import PlanEntry, RenamePlan
from renamer.infra.preview_store import (
    PREVIEW_SCHEMA_VERSION,
    PreviewSnapshot,
    PreviewStore,
    new_snapshot_id,
    utc_now_iso,
)


def test_write_and_read_snapshot(tmp_path) -> None:
    store = PreviewStore(tmp_path / "previews")
    plan = RenamePlan(
        root=tmp_path,
        entries=(PlanEntry(Path("a.txt"), "a.txt", "b.txt"),),
        fingerprint="abc123",
    )
    snapshot = PreviewSnapshot.from_plan(
        plan,
        snapshot_id=new_snapshot_id(),
        created_at=utc_now_iso(),
        recursive=True,
        include_hidden=False,
        rules={"find": "a", "replace": "b"},
    )

    written = store.write(snapshot)
    assert written.is_file()

    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["schema_version"] == PREVIEW_SCHEMA_VERSION

    loaded = store.read(snapshot.snapshot_id)
    assert loaded.snapshot_id == snapshot.snapshot_id
    assert loaded.entries == snapshot.entries


def test_read_missing_snapshot_raises(tmp_path) -> None:
    store = PreviewStore(tmp_path / "previews")
    with pytest.raises(SnapshotNotFoundError):
        store.read("missing-id")


def test_read_rejects_path_escape(tmp_path) -> None:
    store = PreviewStore(tmp_path / "previews")
    with pytest.raises(SnapshotPathError):
        store.read("../../outside")


def test_read_rejects_unsupported_schema_version(tmp_path) -> None:
    store = PreviewStore(tmp_path / "previews")
    snapshot_id = new_snapshot_id()
    store.ensure_root()
    path = store.root / f"{snapshot_id}.json"
    path.write_text(
        json.dumps({"schema_version": 99, "snapshot_id": snapshot_id}),
        encoding="utf-8",
    )
    with pytest.raises(SnapshotInvalidError, match="Unsupported preview schema"):
        store.read(snapshot_id)
