"""Tests for apply application service."""


import pytest

from renamer.app.apply_service import ApplyService
from renamer.app.preview_service import PreviewService
from renamer.domain.errors import CollisionError, PreviewStaleError
from renamer.domain.rules.literal import LiteralReplaceRule
from renamer.infra.filesystem import FilesystemAdapter
from renamer.infra.manifest_store import ManifestStore
from renamer.infra.preview_store import PreviewStore


def test_apply_renames_and_writes_manifest(tmp_path) -> None:
    root = tmp_path / "batch"
    root.mkdir()
    (root / "old_a.txt").write_text("a")
    (root / "old_b.txt").write_text("b")

    preview_store = PreviewStore(tmp_path / "previews")
    manifest_store = ManifestStore(tmp_path / "manifests")
    filesystem = FilesystemAdapter()

    preview = PreviewService(
        filesystem=filesystem,
        preview_store=preview_store,
    )
    preview_result = preview.preview(
        root,
        LiteralReplaceRule(find="old_", replace="new_"),
    )

    apply = ApplyService(
        filesystem=filesystem,
        preview_store=preview_store,
        manifest_store=manifest_store,
    )
    summary = apply.apply(preview_result.snapshot_id)

    assert len(summary.renamed) == 2
    assert (root / "new_a.txt").exists()
    assert (root / "new_b.txt").exists()
    assert summary.manifest_id
    manifest = manifest_store.read(summary.manifest_id)
    assert len(manifest.entries) == 2


def test_apply_aborts_on_stale_preview(tmp_path) -> None:
    root = tmp_path / "batch"
    root.mkdir()
    source = root / "old.txt"
    source.write_text("data")

    preview_store = PreviewStore(tmp_path / "previews")
    manifest_store = ManifestStore(tmp_path / "manifests")
    filesystem = FilesystemAdapter()

    preview = PreviewService(filesystem=filesystem, preview_store=preview_store)
    preview_result = preview.preview(
        root,
        LiteralReplaceRule(find="old", replace="new"),
    )
    source.rename(root / "changed.txt")

    apply = ApplyService(
        filesystem=filesystem,
        preview_store=preview_store,
        manifest_store=manifest_store,
    )
    with pytest.raises(PreviewStaleError):
        apply.apply(preview_result.snapshot_id)


def test_apply_aborts_when_target_appears_after_preview(tmp_path) -> None:
    root = tmp_path / "batch"
    root.mkdir()
    (root / "source.txt").write_text("a")

    preview_store = PreviewStore(tmp_path / "previews")
    manifest_store = ManifestStore(tmp_path / "manifests")
    filesystem = FilesystemAdapter()

    preview = PreviewService(filesystem=filesystem, preview_store=preview_store)
    preview_result = preview.preview(
        root,
        LiteralReplaceRule(find="source", replace="target"),
    )
    (root / "target.txt").write_text("blocking")

    apply = ApplyService(
        filesystem=filesystem,
        preview_store=preview_store,
        manifest_store=manifest_store,
    )
    with pytest.raises(CollisionError):
        apply.apply(preview_result.snapshot_id)
    assert (root / "source.txt").exists()
