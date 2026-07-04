---
id: T3
title: "Build RenamePlan pipeline with whole-batch collision abort"
layer: domain
deps: ["T1", "T2"]
acs: ["AC-11", "AC-13"]
files_hint: ["src/renamer/domain/plan.py", "tests/domain/test_plan.py"]
owner: "TBD lead"
estimate: "M"
status: "todo"
---

# T3 — RenamePlan + collision abort

## Why

Preview/apply parity and collision safety are architectural invariants — derives from [spec AC-11, AC-13](../spec.md), [ADR-0001](../adr/0001-single-rename-plan-for-preview-and-apply.md), and [sad §6 flow: preview → apply](../sad.md).

## What

Add `domain/plan.py` composing scope (T1) + rules (T2) into an immutable `RenamePlan`:

- Each entry: source path, current name, proposed name
- Collision detection: duplicate targets within batch OR target already on disk → abort entire batch (AC-11)
- Plan is the single source of truth for both preview display and apply execution (AC-13 / ADR-0001)

Unit tests in `tests/domain/test_plan.py` for collision scenarios and deterministic plan output.

## Definition of Done

- [ ] Unit tests pass: two files mapping to same target → batch blocked (AC-11)
- [ ] Unit tests pass: proposed name already exists on disk → batch blocked (AC-11)
- [ ] Unit tests pass: plan entries are stable and immutable for apply replay (AC-13)
- [ ] ruff + pytest clean

## Notes

- Hard rule: no partial apply on collision — entire batch blocked at plan time.
- Blocks T7, T8, T9.
