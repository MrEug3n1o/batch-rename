---
id: T2
title: "Implement domain rename rules for literal, numbering, and optional regex"
layer: domain
deps: []
acs: ["AC-04", "AC-05", "AC-09", "AC-15"]
files_hint: ["src/renamer/domain/rules/", "tests/domain/rules/"]
owner: "TBD lead"
estimate: "S"
status: "todo"
---

# T2 — Domain rename rules

## Why

Rename rules are the core transform logic — derives from [spec AC-04, AC-05, AC-09, AC-15](../spec.md) and [ADR-0001](../adr/0001-single-rename-plan-for-preview-and-apply.md) (shared plan inputs).

## What

Add `domain/rules/` with pluggable rule types:

- **Literal find/replace** (default mode) — AC-04 error on invalid syntax
- **Numbering template** — sequential names in sorted file order without gaps (AC-05)
- **Regex mode** — opt-in only when pattern flag set (AC-09)
- **Zero-match reporting** — valid rule, no files → empty result, not an error (AC-15)

Unit tests cover happy paths and invalid-syntax errors with plain-language error types (mapped to CLI codes in T4).

## Definition of Done

- [ ] Unit tests pass for literal replace on sample filenames
- [ ] Unit tests pass for numbering template on five sorted files (AC-05)
- [ ] Unit tests pass for regex mode when enabled and rejection when syntax invalid (AC-04)
- [ ] Unit tests pass for zero-match batch (AC-15)
- [ ] ruff + pytest clean

## Notes

- Rules operate on filename strings only — no path mutation or disk access.
- Parallel with T1 and T4.
