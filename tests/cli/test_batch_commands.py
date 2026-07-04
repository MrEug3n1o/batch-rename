"""Tests for batch CLI commands."""

import json

from typer.testing import CliRunner

from renamer.cli.main import app

runner = CliRunner()


def test_preview_command_table_output(tmp_path, monkeypatch) -> None:
    root = tmp_path / "files"
    root.mkdir()
    (root / "IMG_one.txt").write_text("1")

    monkeypatch.setenv("RENAMER_PREVIEW_DIR", str(tmp_path / "previews"))
    result = runner.invoke(
        app,
        ["preview", str(root), "--find", "IMG_", "--replace", "Photo_"],
    )
    assert result.exit_code == 0
    assert "Preview snapshot:" in result.stdout
    assert "IMG_one.txt  ->  Photo_one.txt" in result.stdout


def test_preview_json_output(tmp_path, monkeypatch) -> None:
    root = tmp_path / "files"
    root.mkdir()
    (root / "a.txt").write_text("1")

    monkeypatch.setenv("RENAMER_PREVIEW_DIR", str(tmp_path / "previews"))
    result = runner.invoke(
        app,
        ["preview", str(root), "--find", "a", "--replace", "b", "--format", "json"],
    )
    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["matched_count"] == 1


def test_apply_and_undo_flow(tmp_path, monkeypatch) -> None:
    root = tmp_path / "files"
    root.mkdir()
    (root / "old.txt").write_text("1")

    preview_dir = tmp_path / "previews"
    manifest_dir = tmp_path / "manifests"
    monkeypatch.setenv("RENAMER_PREVIEW_DIR", str(preview_dir))
    monkeypatch.setenv("RENAMER_MANIFEST_DIR", str(manifest_dir))

    preview = runner.invoke(
        app,
        ["preview", str(root), "--find", "old", "--replace", "new"],
    )
    assert preview.exit_code == 0

    apply = runner.invoke(app, ["apply", "--yes"])
    assert apply.exit_code == 0
    assert "Renamed: 1" in apply.stdout
    assert (root / "new.txt").exists()

    undo = runner.invoke(app, ["undo", "--yes"])
    assert undo.exit_code == 0
    assert "Restored: 1" in undo.stdout
    assert (root / "old.txt").exists()


def test_invalid_rule_exit_code(tmp_path, monkeypatch) -> None:
    root = tmp_path / "files"
    root.mkdir()
    monkeypatch.setenv("RENAMER_PREVIEW_DIR", str(tmp_path / "previews"))
    result = runner.invoke(
        app,
        ["preview", str(root), "--find", "[", "--replace", "", "--regex"],
    )
    assert result.exit_code == 2


def test_preview_zero_matches_exit_zero(tmp_path, monkeypatch) -> None:
    root = tmp_path / "files"
    root.mkdir()
    (root / "other.txt").write_text("1")
    monkeypatch.setenv("RENAMER_PREVIEW_DIR", str(tmp_path / "previews"))
    result = runner.invoke(
        app,
        ["preview", str(root), "--find", "missing", "--replace", "x"],
    )
    assert result.exit_code == 0
    assert "No files matched" in result.stdout


def test_cli_version_flag() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout
