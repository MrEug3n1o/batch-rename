---
id: T8
title: "Implement apply application service with stale check and summary"
layer: app
deps: ["T3", "T5", "T6"]
acs: ["AC-02", "AC-03", "AC-10", "AC-12", "AC-13", "AC-14"]
files_hint: ["src/renamer/app/apply_service.py", "tests/app/test_apply_service.py"]
owner: "TBD lead"
estimate: "M"
status: "todo"
---

# T8 — Apply service

## Why

Apply is the mutating use case with safety gates — derives from [sad §6 apply flow](../sad.md), [spec AC-02–AC-03, AC-10, AC-12–AC-14](../spec.md), and [contracts/cli.md `renamer apply`](../contracts/cli.md).

## What

Add `app/apply_service.py`:

- Load preview snapshot (T6)
- Re-validate freshness: file deleted/renamed since preview → stale abort (AC-12)
- Re-check collisions against current disk state
- Execute renames via filesystem adapter (T5) using frozen plan names (AC-13)
- Write rename manifest via existing manifest_store (AC-03)
- Build summary: renamed / skipped (permission) / blocked counts with reasons (AC-10, AC-14)

Tests cover happy apply, stale abort, permission skip, and summary shape.

## Definition of Done

- [ ] Service tests pass: successful apply renames all matched files (AC-02)
- [ ] Service tests pass: manifest persisted with all pairs (AC-03)
- [ ] Service tests pass: permission-denied files skipped with reasons (AC-10)
- [ ] Service tests pass: stale preview aborts before rename (AC-12)
- [ ] Service tests pass: applied names match preview exactly (AC-13)
- [ ] Service tests pass: summary lists renamed/skipped/blocked (AC-14)
- [ ] ruff + pytest clean

## Notes

- Permission skip ≠ collision abort (sad §4 hard rule).
- Parallel development path with T7/T9 but shares T3/T5/T6 deps.
