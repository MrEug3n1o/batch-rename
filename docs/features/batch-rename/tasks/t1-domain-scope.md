---
id: T1
title: "Implement domain scope matching with recursive, flat, and hidden-file filters"
layer: domain
deps: []
acs: ["AC-07", "AC-08", "AC-16"]
files_hint: ["src/renamer/domain/scope.py", "tests/domain/test_scope.py"]
owner: "TBD lead"
estimate: "S"
status: "todo"
---

# T1 — Domain scope matching

## Why

Scope rules drive which files enter a rename batch — derives from [spec AC-07, AC-08, AC-16](../spec.md) and [sad §5](../sad.md) domain module boundaries.

## What

Add `domain/scope.py` with a pure function (or small class) that walks a declared root folder and yields candidate paths respecting:

- recursive default (`--recursive` true) vs flat-only opt-out (AC-08)
- hidden-file exclusion by default — dot-prefixed and built-in excludes (AC-16)
- path confinement to the declared root (spec §6.1)

Unit tests in `tests/domain/test_scope.py` using in-memory path fixtures (no real disk I/O in domain layer).

## Definition of Done

- [ ] Unit tests pass for recursive inclusion of subfolder files (AC-07)
- [ ] Unit tests pass for flat-only exclusion of subfolder files (AC-08)
- [ ] Unit tests pass for hidden-file exclusion with default scope (AC-16)
- [ ] ruff + pytest clean for touched files

## Notes

- No filesystem adapter here — domain receives path lists or a narrow port if needed; real disk listing stays in T5.
- Shares no files with T2/T4 — can run in parallel.
