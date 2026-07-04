"""Tests for preview application service."""


import pytest

from renamer.app.preview_service import PreviewService
from renamer.domain.errors import NoMatchesInfo
from renamer.domain.rules.literal import LiteralReplaceRule
from renamer.infra.filesystem import FilesystemAdapter
from renamer.infra.preview_store import PreviewStore


def test_preview_lists_pairs_and_leaves_disk_unchanged(tmp_path) -> None:
    root = tmp_path / "exports"
    root.mkdir()
    (root / "IMG_a.txt").write_text("a")
    (root / "IMG_b.txt").write_text("b")

    preview_store = PreviewStore(tmp_path / "previews")
    service = PreviewService(
        filesystem=FilesystemAdapter(),
        preview_store=preview_store,
    )
    result = service.preview(root, LiteralReplaceRule(find="IMG_", replace="Photo_"))

    assert result.matched_count == 2
    assert (root / "IMG_a.txt").exists()
    assert (root / "IMG_b.txt").exists()
    assert preview_store.read(result.snapshot_id).entries


def test_preview_zero_matches_raises_info(tmp_path) -> None:
    root = tmp_path / "empty"
    root.mkdir()
    (root / "other.txt").write_text("x")

    service = PreviewService(
        filesystem=FilesystemAdapter(),
        preview_store=PreviewStore(tmp_path / "previews"),
    )
    with pytest.raises(NoMatchesInfo):
        service.preview(root, LiteralReplaceRule(find="missing", replace="x"))
