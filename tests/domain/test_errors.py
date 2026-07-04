"""Tests for batch domain errors."""

from renamer.domain.errors import (
    CollisionError,
    InvalidRuleError,
    ManifestNotFoundError,
    PreviewStaleError,
    RenamerError,
)


def test_error_codes_match_contract() -> None:
    assert InvalidRuleError("x").code == "batch.invalid_rule"
    assert CollisionError("x").code == "batch.collision_detected"
    assert PreviewStaleError("x").code == "batch.preview_stale"
    assert ManifestNotFoundError("x").code == "batch.manifest_not_found"


def test_error_carries_details() -> None:
    err = CollisionError(
        "collision",
        details={"target": "photo.jpg", "sources": ["a/photo.jpg"]},
    )
    assert err.message == "collision"
    assert err.details["target"] == "photo.jpg"


def test_renamer_error_is_exception() -> None:
    assert issubclass(InvalidRuleError, RenamerError)
