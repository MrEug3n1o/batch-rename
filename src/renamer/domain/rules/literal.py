"""Literal and regex find/replace rename rules."""

from __future__ import annotations

import re
from dataclasses import dataclass

from renamer.domain.errors import InvalidRuleError


@dataclass(frozen=True)
class LiteralReplaceRule:
    find: str
    replace: str = ""
    use_regex: bool = False
    _pattern: re.Pattern[str] | None = None

    def __post_init__(self) -> None:
        if not self.find:
            raise InvalidRuleError("Find text is required for a literal replace rule")
        pattern: re.Pattern[str] | None = None
        if self.use_regex:
            try:
                pattern = re.compile(self.find)
            except re.error as exc:
                raise InvalidRuleError(f"Invalid regular expression: {exc}") from exc
        object.__setattr__(self, "_pattern", pattern)

    def apply(self, filename: str, *, index: int) -> str:
        del index
        if self._pattern is not None:
            return self._pattern.sub(self.replace, filename)
        return filename.replace(self.find, self.replace)
