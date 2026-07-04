"""Pure scope filtering for batch rename candidates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

BUILTIN_EXCLUDED_NAMES = frozenset({".DS_Store", "Thumbs.db", "desktop.ini"})


@dataclass(frozen=True)
class ScopeOptions:
    recursive: bool = True
    include_hidden: bool = False


def is_hidden_name(name: str) -> bool:
    if name.startswith("."):
        return True
    return name in BUILTIN_EXCLUDED_NAMES


def is_in_scope(relative_path: Path, options: ScopeOptions) -> bool:
    if ".." in relative_path.parts:
        return False
    if not options.recursive and len(relative_path.parts) > 1:
        return False
    if not options.include_hidden and is_hidden_name(relative_path.name):
        return False
    return True


def filter_scoped_paths(relative_paths: list[Path], options: ScopeOptions) -> list[Path]:
    """Return sorted relative paths that pass scope filters."""
    scoped = [rel for rel in relative_paths if is_in_scope(rel, options)]
    return sorted(scoped)
