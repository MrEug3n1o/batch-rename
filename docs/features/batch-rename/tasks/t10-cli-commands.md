---
id: T10
title: "Wire Typer CLI commands preview, apply, and undo"
layer: ports
deps: ["T7", "T8", "T9"]
acs: ["AC-01", "AC-02", "AC-06", "AC-14"]
files_hint: ["src/renamer/cli/commands/batch.py", "tests/cli/test_batch_commands.py"]
owner: "TBD lead"
estimate: "M"
status: "todo"
---

# T10 — CLI commands

## Why

CLI is the declared surface — derives from [contracts/cli.md](../contracts/cli.md), [sad target_surfaces: cli](../sad.md), and [spec AC-01, AC-02, AC-06, AC-14](../spec.md).

## What

Add `cli/commands/batch.py` with Typer subcommands:

- `renamer preview` — flags per cli.md; table/json output; exit codes
- `renamer apply` — `--snapshot-id`; summary output (AC-14)
- `renamer undo` — `--manifest-id` or latest

Wire services from app layer; map domain errors to stderr messages + exit codes per contract.

CLI tests via Typer `CliRunner` in `tests/cli/test_batch_commands.py`.

## Definition of Done

- [ ] CLI tests pass for preview happy path output shape (AC-01)
- [ ] CLI tests pass for apply success + summary (AC-02, AC-14)
- [ ] CLI tests pass for undo restore (AC-06)
- [ ] CLI tests pass for error exit codes matching cli.md
- [ ] ruff + pytest clean

## Notes

- Do not register in main.py yet — T11 handles wiring.
- `--format json` must match PreviewResult / ApplyResult schemas in cli.md.
