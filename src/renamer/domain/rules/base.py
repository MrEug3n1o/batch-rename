"""Rename rule protocol."""

from __future__ import annotations

from typing import Protocol


class RenameRule(Protocol):
    def apply(self, filename: str, *, index: int) -> str:
        """Return the proposed filename for the given index (1-based batch order)."""
        ...
