"""Scaffold smoke tests."""

import shutil
import subprocess
import sys

import renamer
from renamer.cli.main import app


def test_package_imports() -> None:
    assert renamer.__version__ == "0.1.0"


def test_cli_app_is_typer() -> None:
    assert app.info.name == "renamer"


def test_cli_help_module_exits_zero() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "renamer.cli.main", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "Safe batch file renaming" in result.stdout


def test_cli_help_console_script_exits_zero() -> None:
    renamer_bin = shutil.which("renamer")
    assert renamer_bin is not None, "renamer console script must be on PATH after install"

    result = subprocess.run(
        [renamer_bin, "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "Safe batch file renaming" in result.stdout
