"""Tests for manifest JSON storage."""

import json

import pytest

from renamer.domain.errors import (
    ManifestInvalidError,
    ManifestNotFoundError,
    ManifestPathError,
)
from renamer.infra.manifest_store import (
    DEFAULT_MANIFEST_ROOT,
    MANIFEST_SCHEMA_VERSION,
    ManifestEntry,
    ManifestStore,
    RenameManifest,
    new_manifest_id,
    utc_now_iso,
)


def test_default_root_constant() -> None:
    assert DEFAULT_MANIFEST_ROOT == ManifestStore.default().root


def test_write_and_read_manifest(tmp_path) -> None:
    store = ManifestStore(tmp_path / "manifests")
    manifest = RenameManifest(
        manifest_id=new_manifest_id(),
        created_at=utc_now_iso(),
        entries=(
            ManifestEntry(old_name="a.txt", new_name="b.txt"),
            ManifestEntry(old_name="c.txt", new_name="d.txt"),
        ),
    )

    written = store.write(manifest)
    assert written.is_file()

    on_disk = json.loads(written.read_text(encoding="utf-8"))
    assert on_disk["schema_version"] == MANIFEST_SCHEMA_VERSION

    loaded = store.read(manifest.manifest_id)
    assert loaded.manifest_id == manifest.manifest_id
    assert loaded.entries == manifest.entries


def test_read_missing_manifest_raises(tmp_path) -> None:
    store = ManifestStore(tmp_path / "manifests")

    with pytest.raises(ManifestNotFoundError, match="missing-id"):
        store.read("missing-id")


def test_ensure_root_creates_directory(tmp_path) -> None:
    root = tmp_path / "nested" / "manifests"
    store = ManifestStore(root)

    assert not root.exists()
    store.ensure_root()
    assert root.is_dir()


def test_read_rejects_path_escape(tmp_path) -> None:
    store = ManifestStore(tmp_path / "manifests")

    with pytest.raises(ManifestPathError):
        store.read("../../outside")


def test_read_rejects_unsupported_schema_version(tmp_path) -> None:
    store = ManifestStore(tmp_path / "manifests")
    manifest_id = new_manifest_id()
    store.ensure_root()
    path = store.root / f"{manifest_id}.json"
    path.write_text(
        json.dumps(
            {
                "schema_version": 99,
                "manifest_id": manifest_id,
                "created_at": utc_now_iso(),
                "entries": [],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ManifestInvalidError, match="Unsupported manifest schema version"):
        store.read(manifest_id)


def test_read_rejects_malformed_json(tmp_path) -> None:
    store = ManifestStore(tmp_path / "manifests")
    manifest_id = new_manifest_id()
    store.ensure_root()
    path = store.root / f"{manifest_id}.json"
    path.write_text("{not-json", encoding="utf-8")

    with pytest.raises(ManifestInvalidError, match="not valid JSON"):
        store.read(manifest_id)
