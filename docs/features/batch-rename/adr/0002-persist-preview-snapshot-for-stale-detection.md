---
status: Accepted
owner: "Architect"
reviewers: ["Tech Lead"]
updated_at: "2026-07-04"
feature_size: "S"
ticket: "batch-rename"
---

# 0002 — Persist preview snapshot for stale detection before apply

- **Status:** Accepted
- **Date:** 2026-07-04
- **Deciders:** Architect + Tech Lead (design session)

## Context

AC-12 requires apply to abort when filesystem state changed since preview. The CLI may run preview and apply as separate invocations minutes apart. An in-memory-only preview cannot survive process exit or detect concurrent file changes reliably.

## Decision drivers

- Cross-context AC-12 (stale batch).
- CLI default workflow: preview then explicit apply command.
- No server session store available.

## Considered options

1. **JSON preview snapshot on disk** — stores plan fingerprint, pairs, scope metadata, timestamp; apply validates.
2. **In-memory only with same-process apply** — fails AC-12 for separate commands and process restart.
3. **Recompute on apply and diff** — possible but harder to explain stale state to Developer.

## Decision outcome

**Chosen:** `infra/preview_store.py` writes a snapshot file (default under system temp or `~/.renamer/previews/`). Apply requires snapshot id or latest; validates each source path still exists with expected name before renaming.

## Consequences

**Positive**
- Clear stale detection with plain-language error.
- Supports audit of what Developer confirmed.

**Negative**
- Orphan snapshots if Developer never applies; needs TTL cleanup later.

**Neutral**
- Snapshot schema version field mirrors manifest pattern.

## Links

- Spec: [[../spec.md]] — AC-12
- SAD: [[../sad.md]] §4, §5, §6
- Related ADR: [[0001-compute-preview-and-apply-from-one-renameplan-pipeline]]
