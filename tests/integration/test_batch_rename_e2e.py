"""End-to-end batch rename CLI tests."""

import os
import subprocess
import sys
from pathlib import Path


def _run_renamer(args: list[str], *, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "renamer.cli.main", *args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_preview_apply_undo_subprocess(tmp_path) -> None:
    root = tmp_path / "batch"
    root.mkdir()
    (root / "foo_a.txt").write_text("a")
    (root / "foo_b.txt").write_text("b")

    env = os.environ.copy()
    env["RENAMER_PREVIEW_DIR"] = str(tmp_path / "previews")
    env["RENAMER_MANIFEST_DIR"] = str(tmp_path / "manifests")
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[2] / "src")

    preview = _run_renamer(
        ["preview", str(root), "--find", "foo_", "--replace", "bar_"],
        env=env,
    )
    assert preview.returncode == 0, preview.stderr
    assert "Matched: 2 files" in preview.stdout

    apply = _run_renamer(["apply", "--yes"], env=env)
    assert apply.returncode == 0, apply.stderr
    assert (root / "bar_a.txt").exists()
    assert (root / "bar_b.txt").exists()

    undo = _run_renamer(["undo", "--yes"], env=env)
    assert undo.returncode == 0, undo.stderr
    assert (root / "foo_a.txt").exists()
    assert (root / "foo_b.txt").exists()


def test_collision_aborts_preview(tmp_path) -> None:
    root = tmp_path / "batch"
    root.mkdir()
    (root / "a.txt").write_text("a")
    (root / "b.txt").write_text("b")

    env = os.environ.copy()
    env["RENAMER_PREVIEW_DIR"] = str(tmp_path / "previews")
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[2] / "src")

    result = _run_renamer(
        ["preview", str(root), "--find", ".*", "--replace", "same.txt", "--regex"],
        env=env,
    )
    assert result.returncode == 1
    assert "collision" in result.stderr.lower() or "same name" in result.stderr.lower()


def test_stale_apply_aborts(tmp_path) -> None:
    root = tmp_path / "batch"
    root.mkdir()
    source = root / "old.txt"
    source.write_text("data")

    env = os.environ.copy()
    env["RENAMER_PREVIEW_DIR"] = str(tmp_path / "previews")
    env["RENAMER_MANIFEST_DIR"] = str(tmp_path / "manifests")
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[2] / "src")

    preview = _run_renamer(
        ["preview", str(root), "--find", "old", "--replace", "new"],
        env=env,
    )
    assert preview.returncode == 0

    source.rename(root / "gone.txt")
    apply = _run_renamer(["apply", "--yes"], env=env)
    assert apply.returncode == 1
    assert "no longer valid" in apply.stderr.lower() or "stale" in apply.stderr.lower()
