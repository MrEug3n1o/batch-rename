"""Tests for reverse application service."""


from renamer.app.apply_service import ApplyService
from renamer.app.preview_service import PreviewService
from renamer.app.reverse_service import ReverseService
from renamer.domain.rules.literal import LiteralReplaceRule
from renamer.infra.filesystem import FilesystemAdapter
from renamer.infra.manifest_store import ManifestStore
from renamer.infra.preview_store import PreviewStore


def test_undo_restores_original_names(tmp_path) -> None:
    root = tmp_path / "batch"
    root.mkdir()
    (root / "old_a.txt").write_text("a")
    (root / "old_b.txt").write_text("b")

    preview_store = PreviewStore(tmp_path / "previews")
    manifest_store = ManifestStore(tmp_path / "manifests")
    filesystem = FilesystemAdapter()

    preview = PreviewService(filesystem=filesystem, preview_store=preview_store)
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

    reverse = ReverseService(filesystem=filesystem, manifest_store=manifest_store)
    undo_summary = reverse.undo(summary.manifest_id)

    assert undo_summary.restored_count == 2
    assert (root / "old_a.txt").exists()
    assert (root / "old_b.txt").exists()
