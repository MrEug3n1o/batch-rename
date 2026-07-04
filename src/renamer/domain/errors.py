"""Domain exceptions mapped to user-facing CLI messages."""

from __future__ import annotations

from typing import Any


class RenamerError(Exception):
    """Base error for renamer domain failures."""

    code: str = "renamer.error"

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ManifestNotFoundError(RenamerError):
    """Raised when a requested manifest does not exist."""

    code = "batch.manifest_not_found"


class ManifestInvalidError(RenamerError):
    """Raised when manifest JSON is malformed or unsupported."""

    code = "batch.manifest_invalid"


class ManifestPathError(RenamerError):
    """Raised when a manifest id resolves outside the store root."""

    code = "batch.manifest_path_invalid"


class InvalidRuleError(RenamerError):
    """Raised when a rename rule has invalid syntax."""

    code = "batch.invalid_rule"


class CollisionError(RenamerError):
    """Raised when a rename batch would collide on target names."""

    code = "batch.collision_detected"


class PreviewStaleError(RenamerError):
    """Raised when preview inputs changed before apply."""

    code = "batch.preview_stale"


class InvalidPathError(RenamerError):
    """Raised when a batch path is invalid or escapes scope."""

    code = "batch.invalid_path"


class PathUnreadableError(RenamerError):
    """Raised when the batch folder cannot be read."""

    code = "batch.path_unreadable"


class SnapshotNotFoundError(RenamerError):
    """Raised when a preview snapshot does not exist."""

    code = "batch.snapshot_not_found"


class SnapshotInvalidError(RenamerError):
    """Raised when preview snapshot JSON is malformed."""

    code = "batch.snapshot_invalid"


class SnapshotRequiredError(RenamerError):
    """Raised when apply is attempted without a preview snapshot."""

    code = "batch.snapshot_required"


class SnapshotPathError(RenamerError):
    """Raised when a snapshot id resolves outside the store root."""

    code = "batch.snapshot_invalid"


class PermissionDeniedError(RenamerError):
    """Raised when a file cannot be renamed due to permissions."""

    code = "batch.permission_denied"


class RestoreFailedError(RenamerError):
    """Raised when undo cannot restore a file."""

    code = "batch.restore_failed"


class NoMatchesInfo(RenamerError):
    """Informational: valid rule matched zero files (not a failure)."""

    code = "batch.no_matches"
