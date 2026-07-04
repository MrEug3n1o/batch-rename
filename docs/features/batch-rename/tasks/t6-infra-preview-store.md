---
id: T6
title: "Implement preview snapshot store per ADR-0002"
layer: infra
deps: ["T4"]
acs: ["AC-01", "AC-12"]
files_hint: ["src/renamer/infra/preview_store.py", "tests/infra/test_preview_store.py"]
owner: "TBD lead"
estimate: "S"
status: "todo"
---

# T6 — Preview snapshot store

## Why

Preview snapshots enable stale detection between preview and apply — derives from [ADR-0002](../adr/0002-preview-snapshot-for-stale-detection.md) and [spec AC-01, AC-12](../spec.md).

## What

Add `infra/preview_store.py` mirroring manifest_store patterns:

- Write `PreviewSnapshot` JSON (snapshot_id, root path, plan entries, schema_version, timestamp)
- Read by snapshot_id; validate schema_version
- Path validation — no escape outside configured preview directory

Unit/integration tests for round-trip write/read and stale detection inputs.

## Definition of Done

- [ ] Unit tests pass for snapshot write + read round-trip
- [ ] Unit tests pass for schema_version mismatch rejection
- [ ] Unit tests pass for invalid snapshot_id / path traversal rejection
- [ ] ruff + pytest clean

## Notes

- Follow hardened patterns from scaffold `manifest_store.py` review.
- Parallel with T5 after T4.
