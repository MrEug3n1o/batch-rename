---
id: T9
title: "Implement reverse apply application service"
layer: app
deps: ["T3", "T5"]
acs: ["AC-06"]
files_hint: ["src/renamer/app/reverse_service.py", "tests/app/test_reverse_service.py"]
owner: "TBD lead"
estimate: "S"
status: "todo"
---

# T9 — Reverse service

## Why

Manifest-based undo is a core recovery path — derives from [spec AC-06](../spec.md), [sad §6 undo flow](../sad.md), and repo [ADR-0003](../../adr/0003-file-based-manifest-storage.md).

## What

Add `app/reverse_service.py`:

- Load rename manifest from manifest_store
- Reverse each old→new pair via filesystem adapter (T5)
- Report count of restored files (AC-06)
- Handle missing files gracefully with clear errors

Tests with tmp_path + written manifest fixture.

## Definition of Done

- [ ] Service tests pass: all manifest pairs restored to original names (AC-06)
- [ ] Service tests pass: restore count reported in summary
- [ ] ruff + pytest clean

## Notes

- Does not need preview_store — only manifest_store + filesystem.
- Can proceed in parallel with T7/T8 once T3+T5 done.
