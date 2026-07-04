---
id: T7
title: "Implement preview application service"
layer: app
deps: ["T3", "T5", "T6"]
acs: ["AC-01", "AC-04", "AC-15"]
files_hint: ["src/renamer/app/preview_service.py", "tests/app/test_preview_service.py"]
owner: "TBD lead"
estimate: "M"
status: "todo"
---

# T7 — Preview service

## Why

Orchestrates the preview use case — derives from [sad §6 preview flow](../sad.md), [spec AC-01, AC-04, AC-15](../spec.md), and [contracts/cli.md `renamer preview`](../contracts/cli.md).

## What

Add `app/preview_service.py`:

- Accept folder path + rule options
- Build RenamePlan via domain (T3)
- Persist snapshot via preview_store (T6)
- Return pairs for CLI display
- On invalid rule → raise domain error (AC-04)
- On zero matches → report empty result, no snapshot side effects beyond optional empty state (AC-15)
- **Must not rename files on disk** (AC-01)

Tests in `tests/app/test_preview_service.py` with fakes or tmp_path.

## Definition of Done

- [ ] Service tests pass: preview lists old→new pairs and disk unchanged (AC-01)
- [ ] Service tests pass: invalid rule surfaces plain error (AC-04)
- [ ] Service tests pass: zero matches reported, no renames (AC-15)
- [ ] ruff + pytest clean

## Notes

- Depends on T3, T5 (file listing), T6 (persistence).
