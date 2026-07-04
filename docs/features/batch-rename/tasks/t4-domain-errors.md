---
id: T4
title: "Add batch domain errors mapped to CLI error codes"
layer: domain
deps: []
acs: ["AC-04", "AC-11", "AC-12"]
files_hint: ["src/renamer/domain/errors.py", "tests/domain/test_errors.py"]
owner: "TBD lead"
estimate: "S"
status: "todo"
---

# T4 — Batch domain errors

## Why

Typed errors with plain-language messages feed CLI exit codes — derives from [spec AC-04, AC-11, AC-12](../spec.md) and [contracts/cli.md error outcomes](../contracts/cli.md).

## What

Extend existing `domain/errors.py` (scaffold base + manifest errors) with batch-specific exceptions:

- Invalid rule syntax (AC-04)
- Name collision detected (AC-11)
- Stale preview / snapshot mismatch (AC-12)
- Each maps to a stable error code string consumed by CLI layer

Unit tests assert message text is actionable and codes match cli.md table.

## Definition of Done

- [ ] Typed exceptions exist for each batch error class with plain-language messages
- [ ] Unit tests verify error code mapping matches contracts/cli.md
- [ ] ruff + pytest clean

## Notes

- Extends scaffold errors — preserve existing manifest error types.
- Parallel with T1/T2; unblocks T5 and T6.
