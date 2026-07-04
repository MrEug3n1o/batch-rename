---
status: Accepted
owner: "Architect"
reviewers: ["Tech Lead"]
updated_at: "2026-07-04"
feature_size: "S"
ticket: "batch-rename"
---

# 0001 — Compute preview and apply from one RenamePlan pipeline

- **Status:** Accepted
- **Date:** 2026-07-04
- **Deciders:** Architect + Tech Lead (design session)

## Context

batch-rename requires preview/apply parity (CONTEXT invariant, AC-13): the Developer must see exactly what apply will attempt. Splitting preview and apply logic into separate code paths invites drift and silent data loss.

## Decision drivers

- Spec goal: preview-before-apply as normal workflow.
- Domain invariant: same rules and collision policy for preview and apply.
- Size S — minimize duplicate logic.

## Considered options

1. **Single RenamePlan builder** — domain produces immutable plan; preview renders; apply executes same plan.
2. **Separate preview and apply calculators** — risk divergence; duplicated collision checks.
3. **Apply recomputes from rules at confirm time** — simpler storage but harder to prove parity and stale detection.

## Decision outcome

**Chosen:** Single RenamePlan pipeline in `domain/plan.py`. Preview and apply both consume the same structure; apply loads a snapshot that embeds the serialized plan.

## Consequences

**Positive**
- AC-13 testable by comparing snapshot plan to execution.
- Collision abort runs once in domain.

**Negative**
- Plan object must be serializable for snapshot persistence.

**Neutral**
- Rule plugins must be pure functions over filename strings.

## Links

- Spec: [[../spec.md]] — AC-13, US-01, US-02
- SAD: [[../sad.md]] §4, §5, §6
- Related ADR: [[0002-persist-preview-snapshot-for-stale-detection]]
