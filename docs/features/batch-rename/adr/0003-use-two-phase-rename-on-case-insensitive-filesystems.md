---
status: Accepted
owner: "Architect"
reviewers: ["Tech Lead"]
updated_at: "2026-07-04"
feature_size: "S"
ticket: "batch-rename"
---

# 0003 — Use two-phase rename on case-insensitive filesystems

- **Status:** Accepted
- **Date:** 2026-07-04
- **Deciders:** Architect + Tech Lead (design session)

## Context

On case-insensitive default volumes (macOS, Windows), renaming `Photo.JPG` to `photo.jpg` may appear as a no-op or cause overwrite surprises. batch-rename targets cross-platform Developers; architecture-map lists platform semantics as a first-class concern.

## Decision drivers

- Cross-platform CLI requirement.
- Safety goal: no silent data loss.
- Spec collision abort does not alone solve case-only rename mechanics.

## Considered options

1. **Two-phase rename via temporary suffix** — first rename to unique temp name, then to target.
2. **Detect and reject case-only renames** — safe but blocks legitimate use cases.
3. **Platform-specific single-phase only** — simpler on Linux, broken on macOS/Windows.

## Decision outcome

**Chosen:** `infra/filesystem.py` detects case-insensitive volume behavior and uses a two-phase rename (via `.renamer-tmp-<uuid>` intermediate) when a direct rename would be ambiguous or a no-op.

## Consequences

**Positive**
- Consistent behavior across CI matrix OSes.
- Reverse apply can reuse same helper.

**Negative**
- Doubles rename syscalls for affected files.
- Temp name must not collide with existing files.

**Neutral**
- Linux case-sensitive paths use single-phase when safe.

## Links

- Spec: [[../spec.md]] — US-02, safety NFR
- SAD: [[../sad.md]] §4, §11
- Related ADR: [[0001-compute-preview-and-apply-from-one-renameplan-pipeline]]
