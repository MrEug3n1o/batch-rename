---
id: T5
title: "Implement filesystem adapter with two-phase rename on case-insensitive volumes"
layer: infra
deps: ["T4"]
acs: ["AC-02", "AC-10", "AC-13"]
files_hint: ["src/renamer/infra/filesystem.py", "tests/infra/test_filesystem.py"]
owner: "TBD lead"
estimate: "M"
status: "todo"
---

# T5 — Filesystem adapter

## Why

All disk mutations go through infra — derives from [sad §5](../sad.md), [ADR-0003](../adr/0003-two-phase-rename-on-case-insensitive-fs.md), and [spec AC-02, AC-10, AC-13](../spec.md).

## What

Add `infra/filesystem.py` with:

- List files under root respecting scope flags (delegates scope logic to domain)
- Rename single file; detect write-permission failures and report path + reason (AC-10)
- Two-phase rename when source/target differ only by case on case-insensitive volumes (ADR-0003)
- Apply renames in plan order; skip protected files without aborting unrelated renames (AC-10)

Integration tests with `tmp_path` fixture.

## Definition of Done

- [ ] Integration tests pass for successful rename of plan entries (AC-02, AC-13)
- [ ] Integration tests pass: read-only file skipped with reason, others proceed (AC-10)
- [ ] Integration tests pass for case-only rename via two-phase strategy (ADR-0003)
- [ ] ruff + pytest clean

## Notes

- Does not write manifests — that stays in existing `manifest_store.py` (T8).
- Parallel with T6 after T4.
