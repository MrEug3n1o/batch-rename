---
status: Accepted
owner: "Architect"
reviewers: ["Tech Lead"]
updated_at: "2026-07-04"
feature_size: "S"
ticket: "greenfield-foundation"
---

# 0003 — Persist rename manifests as JSON files on disk

- **Status:** Accepted
- **Date:** 2026-07-04
- **Deciders:** Architect + project owner (survey foundation session)

## Context

batch-rename requires every successful apply to write a rename manifest and support reverse apply (US-05, AC-03, AC-06). The product has no multi-user server, sync, or query requirements in v1. A persistence approach must be chosen before implement scaffolds storage code.

## Decision drivers

- Local-only operation; Developer already has filesystem access.
- Manifest must survive process exit for undo days later.
- No migrations infrastructure desired for v1 (size-S, no database in spec).
- Audit trail per apply (old→new pairs).

## Considered options

1. **SQLite database** — queryable history; adds migration tool, schema versioning, and backup complexity for a single-user CLI.
2. **JSON manifest files** — one file per apply under `~/.renamer/manifests/` (configurable); human-readable, easy reverse apply.
3. **Append-only log file** — simpler writes; harder to reverse a single apply cleanly.

## Decision outcome

**Chosen:** JSON manifest files. Matches spec's rename manifest concept, avoids database scaffolding, and keeps reverse apply a straightforward read-and-rename operation. Default directory `~/.renamer/manifests/` with override via config flag or env var.

## Consequences

**Positive**
- No migration tool or DB in scaffold (S3 scaffold task becomes manifest storage smoke test).
- Developers can inspect or back up manifest files directly.

**Negative**
- No built-in query across many applies without listing files.
- Schema evolution requires a version field and careful readers.

**Neutral**
- SQLite can be added later if history search becomes a product requirement.

## Links

- Spec: [[../features/batch-rename/spec.md]] — US-05, AC-03, AC-06
- SAD: pending — established at `design batch-rename`
- Related ADR: [[0001-use-python-typer-for-cli]], [[0002-layered-src-layout]]
