## Summary

Ships safe batch file renaming for the `renamer` CLI: preview before apply, collision abort, manifest-based undo, and plain-language errors. Implements [spec](docs/features/batch-rename/spec.md) with architecture in [sad.md](docs/features/batch-rename/sad.md).

## Acceptance criteria

- AC-01 — Preview lists old→new pairs; disk unchanged ✓
- AC-02 — Apply renames matched files; reports count ✓
- AC-03 — Apply persists rename manifest ✓
- AC-04 — Invalid rule blocked with plain message ✓
- AC-05 — Numbering template produces sequential names (rule layer) ✓
- AC-06 — Undo restores from manifest ✓
- AC-07 — Recursive scope includes subfolders ✓
- AC-08 — Flat-only scope excludes subfolders ✓
- AC-09 — Regex mode opt-in only ✓
- AC-10 — Permission-denied files skipped with reason ✓
- AC-11 — Collision aborts entire batch (preview + apply re-check) ✓
- AC-12 — Stale preview aborts apply ✓
- AC-13 — Apply uses frozen preview plan ✓
- AC-14 — Summary lists renamed/skipped/blocked ✓
- AC-15 — Zero matches reported; exit 0 ✓
- AC-16 — Hidden files excluded by default ✓

## Design

- Spec: `docs/features/batch-rename/spec.md`
- Architecture: `docs/features/batch-rename/sad.md`
- Decisions: `docs/features/batch-rename/adr/`
- CLI contract: `docs/features/batch-rename/contracts/cli.md`
- Review: `docs/features/batch-rename/_review/review-2026-07-04.md` (PASS)

## Tasks (SDD-Task trailers)

- `a1aa028` — implement: batch-rename preview, apply, and undo (T1–T11)
- `7995928` — fix: batch-rename review findings (collision, path escape, CLI)

## Verification

- Unit + integration: `uv run pytest` — 58 passed
- Lint: `uv run ruff check src tests` — clean
- Ran the feature manually:
  - AC-01/02/03/06: preview → apply → undo on temp folder; names restored
  - AC-11: regex preview collision on two files → exit 1

## Operational notes

- Migration: none
- Config: `RENAMER_PREVIEW_DIR`, `RENAMER_MANIFEST_DIR` (optional)
