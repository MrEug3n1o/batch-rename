# Changelog — batch-rename

## batch-rename — Safe CLI batch file renaming with preview, apply, and undo

**What:** The `renamer` CLI now supports batch file renaming: preview proposed name changes before anything is written, apply after confirmation, and undo via a persisted rename manifest.

**Why:** Developers routinely batch-rename exports and assets but lack a safe-by-default CLI workflow with preview-first flow and recovery. See [spec](./spec.md) §1–§2. Key decisions: single RenamePlan for preview/apply parity ([ADR-0001](./adr/0001-compute-preview-and-apply-from-one-renameplan-pipeline.md)), preview snapshots for stale detection ([ADR-0002](./adr/0002-persist-preview-snapshot-for-stale-detection.md)), two-phase rename on case-insensitive volumes ([ADR-0003](./adr/0003-use-two-phase-rename-on-case-insensitive-filesystems.md)).

**How to use:**

```bash
renamer preview ./folder --find OLD_ --replace NEW_
renamer apply --yes
renamer undo --yes
```

See [CLI contract](./contracts/cli.md) for flags (`--number-template`, `--regex`, `--no-recursive`, `--format json`, etc.).

**Operational notes:**
- Migration: none (file-based JSON snapshots and manifests under `~/.renamer/` by default).
- Config: `RENAMER_PREVIEW_DIR`, `RENAMER_MANIFEST_DIR` override storage roots.
- Rollback: `renamer undo` restores names from the last apply manifest; no server deploy step.

**Acceptance criteria delivered:** AC-01 through AC-04, AC-06 through AC-16 (preview/apply/undo, rules, scope, collision abort, stale detection, permission skip, summary). AC-05 numbering logic covered at rule layer; AC-13 parity enforced by snapshot design.

**Verified manually (2026-07-04):**
- AC-01: `preview` listed `foo_old.txt -> bar_new.txt`; file unchanged on disk until apply.
- AC-02/AC-03: `apply --yes` renamed file and wrote manifest id to stdout.
- AC-06: `undo --yes` restored `foo_old.txt` from manifest.
- AC-11: collision preview with two files → same target aborted with exit 1.

**Commits:** `a1aa028` (implement), `7995928` (review fixes).
