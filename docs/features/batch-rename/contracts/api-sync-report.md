---
status: current
updated_at: "2026-07-04"
contract_kind: cli
feature_slug: batch-rename
---

# API sync report — batch-rename

**Interface kind:** CLI (`contracts/cli.md`) — read from `sad.md` `target_surfaces: ["cli"]`.

**data-model.md:** absent — **legal fast-lane skip** (no relational schema change). Field origins traced to existing code (`manifest_store.py`, `domain/errors.py`) and feature ADRs (preview snapshot shape).

**Upstream read:**

| Artifact | Status |
|---|---|
| `spec.md` §4/§5 | read — 9 US, 16 AC |
| `sad.md` §6 | read — 3 flows, alt branches |
| `data-model.md` | absent (legal skip) |
| `architecture-map.md` | read — JSON manifests, no DB |

---

## Section A — field origins

| schema_path | origin | confidence |
|---|---|---|
| RenameManifest.schema_version | existing code — `manifest_store.py` MANIFEST_SCHEMA_VERSION | high |
| RenameManifest.manifest_id | existing code — `manifest_store.py` RenameManifest | high |
| RenameManifest.created_at | existing code — `manifest_store.py` utc_now_iso | high |
| RenameManifest.entries | existing code — `manifest_store.py` ManifestEntry | high |
| ManifestEntry.old_name | existing code — `manifest_store.py` | high |
| ManifestEntry.new_name | existing code — `manifest_store.py` | high |
| PreviewSnapshot.schema_version | feature ADR-0002 — preview snapshot contract | high |
| PreviewSnapshot.snapshot_id | feature ADR-0002 | high |
| PreviewSnapshot.plan_fingerprint | feature ADR-0001 — preview/apply parity | high |
| PreviewSnapshot.entries.relative_path | spec AC-01 — matched file listing | medium |
| PreviewResult.snapshot_id | derived — CLI stdout binding | high |
| ApplySummary.manifest_id | spec AC-03 | high |
| ApplySummary.blocked | spec AC-14, sad §6 Flow 2 | high |
| batch.manifest_not_found | existing code — ManifestNotFoundError (mapping proposed) | high |
| batch.manifest_invalid | existing code — ManifestInvalidError | high |
| batch.collision_detected | spec AC-11, sad Flow 1 alt | high |
| batch.preview_stale | spec AC-12, sad Flow 2 alt | high |
| batch.invalid_rule | spec AC-04, sad Flow 1 alt | high |
| batch.permission_denied | spec AC-10, sad Flow 2 alt | high |

---

## Section B — drift checklist

| # | Check | Result | Notes |
|---|---|---|---|
| 1 | Command ↔ persistence schema **(core)** | ✓ | `preview`/`apply`/`undo` map to PreviewSnapshot + RenameManifest JSON shapes |
| 2 | Error code ↔ repo **(core)** | ✓ | No central registry yet — codes documented as contract proposal; map to `domain/errors.py` at implement |
| 3 | Validation ↔ constraint **(core)** | ✓ | UUID manifest ids, schema_version=1, path containment align with `manifest_store.py` |
| 4 | CLI ↔ sequence **(supporting)** | ✓ | Every §6 alt branch has exit code + error code row |

**Flags:** 0 blocking. **Core:** 3/3 pass. **Supporting:** 1/1 pass.

---

## Coverage cross-check

### spec §5 AC → command/response

| AC | Covered by |
|---|---|
| AC-01 | `preview` success output |
| AC-02 | `apply` success |
| AC-03 | `apply` writes manifest_id |
| AC-04 | `batch.invalid_rule` |
| AC-05 | `preview` + `--number-template` |
| AC-06 | `undo` success |
| AC-07 | `preview` default `--recursive` |
| AC-08 | `preview --no-recursive` |
| AC-09 | `preview --regex` |
| AC-10 | `apply` summary blocked + `batch.permission_denied` |
| AC-11 | `batch.collision_detected` |
| AC-12 | `batch.preview_stale` |
| AC-13 | apply uses snapshot plan (ADR-0001) |
| AC-14 | `ApplySummary` renamed/skipped/blocked |
| AC-15 | exit 0 informational no matches |
| AC-16 | default exclude hidden |

### spec §4 US → command

| US | Command |
|---|---|
| US-01–US-04, US-06, US-07, US-09 | `preview` |
| US-02, US-08 | `apply` |
| US-05 | `undo` |

### sad §6 alt → error

| Flow alt | Error code |
|---|---|
| Flow 1 collision | `batch.collision_detected` |
| Flow 1 invalid rule | `batch.invalid_rule` |
| Flow 1 zero matches | informational (no error code) |
| Flow 2 stale | `batch.preview_stale` |
| Flow 2 permission | `batch.permission_denied` |

---

## Sequence gaps

None identified.

---

## Reconcile notes

Run `/sdd:api batch-rename --reconcile` after `data-model.md` is added or preview_store.py lands with final snapshot schema.
