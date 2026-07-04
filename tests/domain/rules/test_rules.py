"""Tests for rename rules."""

import pytest

from renamer.domain.errors import InvalidRuleError
from renamer.domain.rules.literal import LiteralReplaceRule
from renamer.domain.rules.numbering import NumberingRule


def test_literal_replace() -> None:
    rule = LiteralReplaceRule(find="IMG_", replace="Photo_")
    assert rule.apply("IMG_001.jpg", index=1) == "Photo_001.jpg"


def test_regex_replace() -> None:
    rule = LiteralReplaceRule(find=r"(\d+)", replace=r"id_\1", use_regex=True)
    assert rule.apply("file42.txt", index=1) == "fileid_42.txt"


def test_invalid_regex_raises() -> None:
    with pytest.raises(InvalidRuleError, match="Invalid regular expression"):
        LiteralReplaceRule(find="[", replace="", use_regex=True)


def test_empty_find_raises() -> None:
    with pytest.raises(InvalidRuleError, match="Find text is required"):
        LiteralReplaceRule(find="")


def test_numbering_template_sequence() -> None:
    rule = NumberingRule(template="{n:03}")
    names = ["a.txt", "b.txt", "c.txt", "d.txt", "e.txt"]
    results = [rule.apply(name, index=i + 1) for i, name in enumerate(names)]
    assert results == ["001.txt", "002.txt", "003.txt", "004.txt", "005.txt"]


def test_numbering_with_template_prefix() -> None:
    rule = NumberingRule(template="photo_{n:03}.jpg")
    assert rule.apply("old.jpg", index=1) == "photo_001.jpg"


def test_invalid_numbering_template_raises() -> None:
    with pytest.raises(InvalidRuleError, match="Numbering template"):
        NumberingRule(template="no-placeholder.jpg")
