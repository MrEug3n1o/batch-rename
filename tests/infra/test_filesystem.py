"""Tests for filesystem adapter."""

import stat
from pathlib import Path

import pytest

from renamer.domain.errors import PermissionDeniedError
from renamer.domain.plan import PlanEntry
from renamer.domain.scope import ScopeOptions
from renamer.infra.filesystem import FilesystemAdapter


def test_list_relative_files_recursive(tmp_path) -> None:
    root = tmp_path / "root"
    (root / "sub").mkdir(parents=True)
    (root / "top.txt").write_text("a")
    (root / "sub" / "nested.txt").write_text("b")
    (root / ".hidden").write_text("c")

    adapter = FilesystemAdapter()
    paths = adapter.list_relative_files(root, ScopeOptions(recursive=True))
    assert Path("top.txt") in paths
    assert Path("sub/nested.txt") in paths
    assert Path(".hidden") not in paths


def test_list_relative_files_flat_only(tmp_path) -> None:
    root = tmp_path / "root"
    (root / "sub").mkdir(parents=True)
    (root / "top.txt").write_text("a")
    (root / "sub" / "nested.txt").write_text("b")

    adapter = FilesystemAdapter()
    paths = adapter.list_relative_files(root, ScopeOptions(recursive=False))
    assert paths == [Path("top.txt")]


def test_rename_entry(tmp_path) -> None:
    root = tmp_path
    source = root / "old.txt"
    source.write_text("data")
    entry = PlanEntry(relative_path=Path("old.txt"), old_name="old.txt", new_name="new.txt")

    FilesystemAdapter().rename_entry(root, entry)
    assert not source.exists()
    assert (root / "new.txt").read_text() == "data"


def test_rename_entry_permission_denied(tmp_path) -> None:
    root = tmp_path
    source = root / "old.txt"
    source.write_text("data")
    source.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    entry = PlanEntry(relative_path=Path("old.txt"), old_name="old.txt", new_name="new.txt")

    adapter = FilesystemAdapter()
    with pytest.raises(PermissionDeniedError, match="permission denied"):
        adapter.rename_entry(root, entry)
    source.chmod(stat.S_IWUSR | stat.S_IRUSR)


def test_two_phase_case_only_rename(tmp_path) -> None:
    root = tmp_path
    source = root / "Photo.JPG"
    source.write_text("data")
    entry = PlanEntry(relative_path=Path("Photo.JPG"), old_name="Photo.JPG", new_name="photo.jpg")

    FilesystemAdapter().rename_entry(root, entry)
    assert (root / "photo.jpg").read_text() == "data"


def test_apply_plan_skips_permission_denied(tmp_path) -> None:
    root = tmp_path
    writable = root / "a.txt"
    readonly = root / "b.txt"
    writable.write_text("a")
    readonly.write_text("b")
    readonly.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

    entries = (
        PlanEntry(Path("a.txt"), "a.txt", "a_renamed.txt"),
        PlanEntry(Path("b.txt"), "b.txt", "b_renamed.txt"),
    )
    outcomes = FilesystemAdapter().apply_plan(root, entries)
    readonly.chmod(stat.S_IWUSR | stat.S_IRUSR)

    assert outcomes[0].status == "renamed"
    assert outcomes[1].status == "skipped"
    assert (root / "a_renamed.txt").exists()
    assert (root / "b.txt").exists()
