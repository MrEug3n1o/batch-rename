"""Tests for domain scope filtering."""

from pathlib import Path

from renamer.domain.scope import ScopeOptions, filter_scoped_paths, is_hidden_name, is_in_scope


def test_recursive_includes_subfolder_files() -> None:
    paths = [Path("root.txt"), Path("sub/nested.txt")]
    options = ScopeOptions(recursive=True)
    result = filter_scoped_paths(paths, options)
    assert result == [Path("root.txt"), Path("sub/nested.txt")]


def test_flat_only_excludes_subfolder_files() -> None:
    paths = [Path("root.txt"), Path("sub/nested.txt")]
    options = ScopeOptions(recursive=False)
    result = filter_scoped_paths(paths, options)
    assert result == [Path("root.txt")]


def test_hidden_files_excluded_by_default() -> None:
    paths = [Path("visible.txt"), Path(".hidden"), Path("sub/.secret")]
    options = ScopeOptions(recursive=True, include_hidden=False)
    result = filter_scoped_paths(paths, options)
    assert result == [Path("visible.txt")]


def test_include_hidden_opt_in() -> None:
    paths = [Path("visible.txt"), Path(".hidden")]
    options = ScopeOptions(include_hidden=True)
    result = filter_scoped_paths(paths, options)
    assert result == [Path(".hidden"), Path("visible.txt")]


def test_builtin_excluded_names() -> None:
    assert is_hidden_name(".gitignore")
    assert is_hidden_name(".DS_Store")
    assert not is_hidden_name("photo.jpg")


def test_path_with_parent_escape_rejected() -> None:
    assert not is_in_scope(Path("..") / "outside.txt", ScopeOptions())
