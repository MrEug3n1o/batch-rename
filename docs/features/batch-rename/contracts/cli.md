---
contract_kind: cli
openapi_version: n/a
info:
  title: renamer batch-rename CLI
  version: 0.1.0
  description: >
    Command-line interface for safe batch file renaming — preview before apply,
    collision abort, manifest-based undo. Derived from spec.md, sad.md §6, and
    existing JSON persistence shapes (legal data-model fast-lane skip).
target_surfaces:
  - cli
binary: renamer
---

# CLI contract — batch-rename

Public surface for the `batch-rename` feature. Invoked as subcommands of the `renamer` binary.

## Commands

| Command | User story | Description |
|---|---|---|
| `renamer preview` | US-01, US-03, US-04, US-06, US-07, US-09 | Build a RenamePlan, persist preview snapshot, print old→new pairs. No disk renames. |
| `renamer apply` | US-02, US-08 | Load preview snapshot, validate freshness, execute renames, write manifest, print summary. |
| `renamer undo` | US-05 | Reverse apply from a rename manifest. |

## Global flags

| Flag | Type | Default | Description |
|---|---|---|---|
| `--help` | boolean | — | Print command help and exit 0. |
| `--version` | boolean | — | Print version and exit 0. |
| `--verbose` | boolean | `false` | Extra progress on stderr. |
| `--format` | enum | `table` | Output format: `table` \| `json`. |

Environment overrides:

| Variable | Description |
|---|---|
| `RENAMER_MANIFEST_DIR` | Override default manifest root (`~/.renamer/manifests/`). |
| `RENAMER_PREVIEW_DIR` | Override preview snapshot root (`~/.renamer/previews/`). |

---

## `renamer preview`

**Purpose:** Read-only preview of batch rename (AC-01, AC-05, AC-07, AC-08, AC-09, AC-16).

### Arguments and flags

| Name | Required | Type | Description |
|---|---|---|---|
| `PATH` | yes | path | Root folder for the rename batch. Must stay within resolved absolute path (no escape). |
| `--find` | no* | string | Literal find text in filename (default rule mode). |
| `--replace` | no* | string | Literal replacement text. |
| `--number-template` | no* | string | Numbering template (e.g. `{n:03}`) applied in sorted file order. |
| `--regex` | no | boolean | `false` | When set, `--find` is interpreted as a regular expression. |
| `--recursive` | no | boolean | `true` | Include subfolders. Use `--no-recursive` for flat-only (AC-08). |
| `--include-hidden` | no | boolean | `false` | Include dot-prefixed files (default excludes, AC-16). |

\*At least one rule mechanism required: `--find`/`--replace`, `--number-template`, or `--regex` rule set.

### Success output (exit 0)

**`--format table`** (stdout):

```
Preview snapshot: <snapshot_id>
Matched: <count> files

  old_name  ->  new_name
  ...
```

**`--format json`** (stdout): `PreviewResult` schema (below).

**Side effects:** Writes `PreviewSnapshot` to `<data-store>` (preview directory). Does **not** rename files on disk.

### Error outcomes

| Condition | Exit code | Error code | Maps to |
|---|---|---|---|
| Invalid rule syntax | 2 | `batch.invalid_rule` | AC-04, Flow 1 alt |
| Name collision | 1 | `batch.collision_detected` | AC-11, Flow 1 alt |
| Zero files matched | 0 | — (informational message) | AC-15, Flow 1 alt |
| Path outside scope / escape | 2 | `batch.invalid_path` | spec §6.1 abuse case |
| Unreadable directory | 1 | `batch.path_unreadable` | — |

### Examples

```bash
renamer preview ./exports --find IMG_ --replace Photo_
renamer preview ./photos --number-template "{n:03}" --no-recursive
renamer preview ./lib --find '(\d+)' --replace 'id_\1' --regex
```

---

## `renamer apply`

**Purpose:** Execute a confirmed preview (AC-02, AC-03, AC-10, AC-12, AC-13, AC-14).

### Arguments and flags

| Name | Required | Type | Description |
|---|---|---|---|
| `--snapshot` | no | uuid | Preview snapshot id from prior `preview`. Default: latest in preview dir. |
| `--yes` | no | boolean | `false` | Skip interactive confirm prompt (non-default; preview still required). |

### Success output (exit 0)

**`--format json`:** `ApplySummary` schema.

**`--format table`:**

```
Applied snapshot: <snapshot_id>
Renamed: <n>  Skipped: <n>  Blocked: <n>
Manifest: <manifest_id>

  old_name  ->  new_name  [renamed|skipped|blocked]
  ...
```

**Side effects:** Renames files on `<external-system>`; persists `RenameManifest` (AC-03).

### Error outcomes

| Condition | Exit code | Error code | Maps to |
|---|---|---|---|
| Snapshot not found | 1 | `batch.snapshot_not_found` | — |
| Preview stale | 1 | `batch.preview_stale` | AC-12, Flow 2 alt |
| Snapshot invalid JSON | 1 | `batch.snapshot_invalid` | — |
| Collision at apply time | 1 | `batch.collision_detected` | AC-11 |
| Permission denied (per file) | 0 | `batch.permission_denied` in summary | AC-10, Flow 2 alt |
| No snapshot available | 2 | `batch.snapshot_required` | — |

Partial apply: permission-denied files are **skipped** and listed in summary; collision still **aborts entire batch** before any rename.

### Examples

```bash
renamer preview ./exports --find old --replace new
renamer apply --snapshot 550e8400-e29b-41d4-a716-446655440000
renamer apply   # uses latest snapshot, prompts confirm
```

---

## `renamer undo`

**Purpose:** Reverse apply from manifest (AC-06, Flow 3).

### Arguments and flags

| Name | Required | Type | Description |
|---|---|---|---|
| `--manifest` | no | uuid | Manifest id to reverse. Default: latest manifest. |
| `--yes` | no | boolean | `false` | Skip confirm prompt. |

### Success output (exit 0)

```
Restored: <n> files from manifest <manifest_id>
```

### Error outcomes

| Condition | Exit code | Error code | Maps to |
|---|---|---|---|
| Manifest not found | 1 | `batch.manifest_not_found` | maps to `ManifestNotFoundError` |
| Manifest invalid | 1 | `batch.manifest_invalid` | maps to `ManifestInvalidError` |
| Target file missing | 1 | `batch.restore_failed` | partial restore reported in summary |

### Examples

```bash
renamer undo --manifest 6ba7b810-9dad-11d1-80b4-00c04fd430c8
renamer undo   # latest manifest
```

---

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success (including preview with zero matches — AC-15). |
| 1 | Operation failed (domain error, stale preview, collision on apply). |
| 2 | Usage error (invalid flags, missing required args, invalid path). |

---

## Error envelope

All error messages use a unified shape (stderr for human, JSON when `--format json`):

```json
{
  "code": "batch.collision_detected",
  "message": "Two files would be renamed to the same name: photo.jpg",
  "details": {
    "target": "photo.jpg",
    "sources": ["a/photo.jpg", "b/photo.jpg"]
  }
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `code` | string | yes | Stable snake_case identifier `module.error_name`. |
| `message` | string | yes | Plain-language explanation for the Developer. |
| `details` | object | no | Structured context (paths, ids, field names). |

### Error code registry (contract proposal)

No central error registry in repo yet — implement MUST define these in `domain/errors.py` and map in CLI.

| Code | HTTP-class analogue | Origin |
|---|---|---|
| `batch.invalid_rule` | 400 | Rule parse/validation |
| `batch.collision_detected` | 409 | Domain invariant |
| `batch.preview_stale` | 409 | Cross-context stale snapshot |
| `batch.permission_denied` | 403 | Authorization per file |
| `batch.snapshot_not_found` | 404 | Preview store |
| `batch.snapshot_invalid` | 400 | Preview store |
| `batch.snapshot_required` | 400 | Apply without preview |
| `batch.manifest_not_found` | 404 | Manifest store |
| `batch.manifest_invalid` | 400 | Manifest store |
| `batch.manifest_path_invalid` | 400 | Manifest id validation |
| `batch.invalid_path` | 400 | Scope escape |
| `batch.path_unreadable` | 400 | Filesystem list failure |
| `batch.restore_failed` | 500 | Undo partial failure |
| `batch.no_matches` | — | Informational only (exit 0) |

---

## Data schemas

Derived from existing implementation + feature ADRs (no `data-model.md` — legal fast-lane skip).

### `ManifestEntry`

| Field | Type | Constraints | Origin |
|---|---|---|---|
| `old_name` | string | non-empty basename | `manifest_store.py` ManifestEntry |
| `new_name` | string | non-empty basename | `manifest_store.py` ManifestEntry |

### `RenameManifest`

| Field | Type | Constraints | Origin |
|---|---|---|---|
| `schema_version` | integer | `1` | `manifest_store.py` MANIFEST_SCHEMA_VERSION |
| `manifest_id` | string | UUID, no path chars | `manifest_store.py` |
| `created_at` | string | ISO-8601 UTC | `manifest_store.py` |
| `entries` | array of ManifestEntry | min 1 on successful apply | `manifest_store.py` |

### `PreviewSnapshot`

| Field | Type | Constraints | Origin |
|---|---|---|---|
| `schema_version` | integer | `1` | feature ADR-0002 |
| `snapshot_id` | string | UUID | feature ADR-0002 |
| `created_at` | string | ISO-8601 UTC | feature ADR-0002 |
| `folder_path` | string | absolute resolved path | spec scope |
| `recursive` | boolean | — | US-06 |
| `include_hidden` | boolean | default false | US-09 |
| `rules` | object | rule definition echo | US-03, US-07 |
| `plan_fingerprint` | string | hash of pairs | ADR-0001 parity |
| `entries` | array | `{relative_path, old_name, new_name}` | AC-01 |

### `PreviewResult` (stdout JSON)

| Field | Type | Description |
|---|---|---|
| `snapshot_id` | string | Id for `apply --snapshot` |
| `matched_count` | integer | Files in batch |
| `entries` | array | Preview pairs |

### `ApplySummary` (stdout JSON)

| Field | Type | Description |
|---|---|---|
| `snapshot_id` | string | Applied preview |
| `manifest_id` | string | Written manifest (AC-03) |
| `renamed` | array | Successful renames |
| `skipped` | array | Skipped with reason |
| `blocked` | array | Permission or other blocks (AC-14) |

---

## Versioning

- CLI contract version tracks `pyproject.toml` package version (`0.1.0`).
- Breaking flag or output changes require minor/major bump + CHANGELOG.
- JSON `schema_version` fields version persisted files independently.

## Async / events

<!-- N/A: synchronous CLI only — no events.md -->
