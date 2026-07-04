"""Sequential numbering rename rules."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePath

from renamer.domain.errors import InvalidRuleError


@dataclass(frozen=True)
class NumberingRule:
    template: str

    def __post_init__(self) -> None:
        if "{n" not in self.template:
            raise InvalidRuleError(
                "Numbering template must include an {n} placeholder (e.g. '{n:03}')"
            )

    def apply(self, filename: str, *, index: int) -> str:
        suffix = PurePath(filename).suffix
        formatted = self.template.format(n=index)
        if not PurePath(formatted).suffix and suffix:
            return f"{formatted}{suffix}"
        return formatted
