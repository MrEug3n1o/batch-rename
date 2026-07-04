---
status: Living
updated_at: "2026-07-04"
---

# Domain Context — batch-rename

## Glossary

- **Apply** — the irreversible step that renames every file in a confirmed rename batch on disk. NOT preview (preview shows the plan but changes nothing).
- **Collision** — when two source files map to the same target name, or a proposed target name already exists on disk before apply. NOT a permission error (that is a separate denial).
- **Developer** — a software developer or DevOps practitioner who runs the CLI against a project or export directory. NOT an end-user of the renamed product.
- **Hidden file** — a file whose name starts with a dot (for example version-control metadata) or is on the tool's built-in exclusion list. NOT a file with the hidden attribute on Windows-only semantics unless the platform maps it to the same rule.
- **Preview** — a read-only listing of each matched file's current name and proposed new name before any apply. NOT the post-apply operation log.
- **Rename batch** — the set of files matched by the current folder scope and rule set for one preview or apply operation. NOT the rename manifest from a past apply.
- **Rename manifest** — a persisted record of old-to-new pairs written after a successful apply, used to reverse that apply. NOT preview output (preview is ephemeral until confirmed).
- **Rename rule** — a transformation applied to matched filenames: literal find/replace, optional pattern mode, template tokens, or sequential numbering. NOT folder scope or collision policy (those are separate settings).
- **Reverse apply** — an operation that restores original names using a rename manifest from a prior apply. NOT a generic undo of arbitrary manual renames.

## Invariants

- Preview and apply must compute target names with the same rules and collision policy — what the Developer sees in preview is what apply will attempt.
- If any collision is detected for a rename batch, the entire batch is aborted and no file in that batch is renamed.
- Apply never runs without an explicit confirm step after preview in the default workflow.

## Out of scope

- GUI or desktop drag-and-drop rename — v1 is CLI-only; graphical surfaces are a separate feature.
- In-place editing of file contents — only filenames change, not file bodies.
- Cloud-sync conflict resolution — the tool reports local filesystem errors but does not reconcile remote sync state.
