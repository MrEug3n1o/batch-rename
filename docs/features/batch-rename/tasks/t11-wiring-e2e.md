---
id: T11
title: "Register batch commands and add end-to-end CLI integration tests"
layer: wiring
deps: ["T10"]
acs: ["AC-01", "AC-02", "AC-03", "AC-06", "AC-11", "AC-12", "AC-13"]
files_hint: ["src/renamer/cli/main.py", "tests/integration/test_batch_rename_e2e.py"]
owner: "TBD lead"
estimate: "S"
status: "todo"
---

# T11 — Wiring + e2e

## Why

Final composition and confidence that the full flow works through the real entry point — derives from [sad §6](../sad.md) all three flows and remaining AC integration coverage.

## What

- Register batch commands in `src/renamer/cli/main.py`
- Add `tests/integration/test_batch_rename_e2e.py` exercising subprocess or full CLI stack:
  - preview → apply → verify names + manifest (AC-01, AC-02, AC-03, AC-13)
  - collision preview abort (AC-11)
  - stale apply after file delete (AC-12)
  - undo restores originals (AC-06)

Run full gate: `uv run pytest` + `uv run ruff check`.

## Definition of Done

- [ ] `renamer preview`, `renamer apply`, `renamer undo` reachable from installed entry point
- [ ] E2E tests pass for preview→apply→undo happy path
- [ ] E2E tests pass for collision abort and stale preview
- [ ] Full pytest + ruff gate clean

## Notes

- Last task in the DAG — no downstream deps.
- NFR smoke benchmarks (spec §6) can be a follow-up if timeboxed; not blocking DoD.
