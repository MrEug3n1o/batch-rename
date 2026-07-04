---
status: Draft
owner: "PM"
reviewers: ["Tech Lead"]
updated_at: "2026-07-04"
feature_size: "S"
---

# Spec — batch-rename

> **Glossary:** [CONTEXT](./CONTEXT.md)
> **Reference module / docs / channels used:** None — only the interview + competitive research ideation.

## 1. Context

Developers and DevOps practitioners routinely batch-rename hundreds of files after exports, asset dumps, or build artifacts land with inconsistent names. Manual one-by-one renames are slow and error-prone; existing command-line tools often require remembering dry-run flags, lack durable undo, or collide with similarly named binaries — eroding trust on high-stakes batches.

The renamer project starts greenfield; batch-rename is the first shippable capability. The trigger is the absence of a safe-by-default command-line workflow in this product and repeated pain from preview-less or undo-less workflows in incumbent tools.

The committed approach is a cross-platform command-line tool where preview is the default path, literal find/replace and numbering cover most jobs with optional pattern mode for power users, collisions abort the entire batch, recursive folder scope is on by default with an explicit flat opt-out, and every successful apply writes a rename manifest enabling reverse apply.

## 2. Goals

- Give Developers confidence to rename large batches without fear of silent data loss.
- Make preview-before-apply the normal workflow, not a flag users must remember.
- Provide a durable recovery path after a mistaken apply via rename manifest and reverse apply.

## 3. Non-goals

- Graphical drag-and-drop rename — v1 is command-line only to ship the safety core first.
- Renaming file contents or metadata inside files — filename-only scope keeps blast radius bounded.
- Cloud-sync conflict resolution — local filesystem errors are reported; remote sync state is out of scope.
- Auto-suffix collision disambiguation — v1 aborts the whole batch instead of inventing unexpected names.

## 4. User stories

### US-01: Preview batch rename plan

**As a** Developer
**I want** to see every matched file's current and proposed name before anything changes
**So that** I can verify the rule before risking my files

### US-02: Apply confirmed batch rename

**As a** Developer
**I want** to confirm and execute the previewed rename batch
**So that** all matched files receive their proposed names in one operation

### US-03: Define literal find/replace rules

**As a** Developer
**I want** to replace text in filenames using literal find/replace by default
**So that** I can fix common patterns without learning regular expressions

### US-04: Apply sequential numbering

**As a** Developer
**I want** to assign sequential numbers to matched files via a template
**So that** chaotic exports become ordered sequences like photo or asset libraries

### US-05: Reverse apply from manifest

**As a** Developer
**I want** to restore original names from the last apply's manifest
**So that** I can recover from a mistaken confirm without manual undo of every file

### US-06: Control recursive scope

**As a** Developer
**I want** recursive matching on by default with an explicit flat-only opt-out
**So that** deep photo libraries are covered while I can still limit scope when needed

### US-07: Use optional pattern mode

**As a** Developer
**I want** to opt into pattern-based matching when literal replace is insufficient
**So that** complex filename transforms remain possible without forcing pattern syntax on every user

### US-08: Export post-apply log

**As a** Developer
**I want** a summary of renamed, skipped, and blocked files after apply
**So that** I have an audit trail for support and forensic recovery

### US-09: Exclude hidden files by default

**As a** Developer
**I want** dot-prefixed and built-in excluded files omitted from the rename batch by default
**So that** version-control metadata and system files are not accidentally renamed

## 5. Acceptance criteria

### AC-01 (US-01) — happy path

**Given** a Developer selects a folder with write access and defines a valid rename rule on matched files
**When** the Developer requests a preview of the rename batch
**Then** the system lists each matched file with its current name and proposed new name and changes no files on disk

### AC-02 (US-02) — happy path

**Given** a Developer has reviewed a preview with at least one matched file and all proposed names are collision-free
**When** the Developer confirms apply for that rename batch
**Then** the system renames every matched file to its proposed name and reports how many files were renamed

### AC-03 (US-02) — happy path

**Given** a Developer completes a successful apply
**When** the operation finishes
**Then** the system persists a rename manifest recording every old-to-new pair from that apply

### AC-04 (US-03) — error

**Given** a Developer defines a rename rule with invalid syntax
**When** the Developer requests preview or apply
**Then** the system blocks the operation and tells the Developer what is wrong with the rule in plain language

### AC-05 (US-04) — happy path

**Given** a Developer applies a sequential numbering template to five matched files in sorted order
**When** the Developer previews the rename batch
**Then** the system shows five distinct proposed names following the numbering sequence without gaps in the template order

### AC-06 (US-05) — happy path

**Given** a Developer completed a successful apply that wrote a rename manifest
**When** the Developer requests reverse apply for that manifest
**Then** the system restores every recorded original name and reports how many files were restored

### AC-07 (US-06) — happy path

**Given** a folder contains files in subfolders and the Developer uses default recursive scope
**When** the Developer previews with a matching rule
**Then** the system includes matched files from subfolders in the preview list

### AC-08 (US-06) — happy path

**Given** a Developer opts into flat-only scope on a folder with subfolders
**When** the Developer previews with a matching rule
**Then** the system lists only files directly in the selected folder and excludes subfolder files

### AC-09 (US-07) — happy path

**Given** a Developer explicitly enables pattern mode and supplies a valid pattern rule
**When** the Developer previews the rename batch
**Then** the system applies pattern matching only to opted-in rules and shows the resulting proposed names

### AC-10 (US-02) — authorization

**Given** a Developer previews a batch where at least one matched file lacks write permission
**When** the Developer confirms apply
**Then** the system does not rename the protected files and tells the Developer which files could not be changed and why

### AC-11 (US-01) — domain invariant violation

**Given** a preview would map two or more files to the same target name or to a name that already exists on disk
**When** the Developer requests preview or apply
**Then** the system blocks the entire rename batch and tells the Developer that a name collision was detected

### AC-12 (US-01) — cross-context

**Given** a Developer reviewed a preview and a matched file was deleted or renamed on disk before confirm
**When** the Developer confirms apply
**Then** the system aborts apply for the stale batch and tells the Developer the preview is no longer valid and must be regenerated

### AC-13 (US-02) — domain invariant

**Given** a Developer reviewed a preview with no intervening filesystem changes
**When** the Developer confirms apply
**Then** the system renames each file to exactly the name shown in that preview

### AC-14 (US-08) — happy path

**Given** a Developer completes apply with a mix of renamed, skipped, and blocked files
**When** the operation finishes
**Then** the system shows the Developer a summary listing renamed, skipped, and blocked files with old and new names or blocking reasons where applicable

### AC-15 (US-03) — error

**Given** a Developer defines a valid rule that matches zero files in the selected scope
**When** the Developer requests preview
**Then** the system reports that no files matched and changes nothing on disk

### AC-16 (US-09) — happy path

**Given** a folder contains dot-prefixed files alongside regular files and the Developer uses default scope
**When** the Developer previews with a rule that would match both
**Then** the system excludes hidden files from the rename batch and lists only non-hidden matched files

## 6. Non-functional requirements

| Aspect | Target | Measurement |
|---|---|---|
| Preview latency p95 | ≤ 3000 ms for 1000 matched files | benchmark on local SSD in CI smoke |
| Apply throughput | ≥ 100 files/s | benchmark on local SSD in CI smoke |
| Silent overwrite rate | 0 per release | collision-abort invariant tests in CI |
| Concurrent local access | apply aborts if preview inputs changed | integration test simulating file delete between preview and apply |

## 6.1 Security / privacy

- **Data classification:** internal — operates on local filesystem paths the Developer already can access.
- **Personal data touched:** filenames may contain personal or client identifiers; no new fields collected beyond paths and names already on disk.
- **AuthZ/AuthN impact:** writes gated by operating-system permissions on each file; the tool does not elevate privileges.
- **Abuse cases:**
  - Path escape outside selected folder: system restricts matching to the declared folder scope and reports scope violations.
  - Destructive empty replacement: preview shows blank or invalid resulting names before apply is offered.
  - Repeated apply spam: each apply requires explicit confirm after preview in the default workflow.
- **Security review:** N/A — local command-line tool with no network surface or new auth boundary in v1.

## 7. Metrics / KPIs

- **First-run completion without error** — baseline: 0, target: ≥ 80% within 30 days of first release.
- **Preview-before-apply rate** — baseline: N/A (new tool), target: ≥ 95% of apply operations preceded by preview in the same session within 60 days.
- **Recovery after mistake** — baseline: 0, target: ≥ 50% of self-reported mistake sessions followed by reverse apply within 7 days within 90 days of release.

## 8. Open questions

- [x] None remaining — all decisions resolved during specify interview. — owner: PM, due: n/a

## Test plan

> Inline test plan (quick route). Every task DoD names its tests; this table is the AC→test map for `implement`.

### AC coverage

| AC (§5) | Test name (intent-based) | Level | Expected outcome |
|---|---|---|---|
| AC-01 | preview lists pairs without disk changes | unit + e2e | matched files shown old→new; no renames on disk |
| AC-02 | apply renames all collision-free matches | unit + e2e | every matched file gets proposed name; count reported |
| AC-03 | apply writes rename manifest | integration + e2e | manifest contains every old→new pair from apply |
| AC-04 | invalid rule blocked with plain message | unit + cli | operation blocked; stderr explains rule problem |
| AC-05 | numbering template produces sequential names | unit | five sorted files get distinct numbered names in order |
| AC-06 | undo restores from manifest | integration + e2e | original names restored; restore count reported |
| AC-07 | recursive scope includes subfolders | unit | matched files from nested folders appear in plan |
| AC-08 | flat-only scope excludes subfolders | unit | only direct children of root listed |
| AC-09 | regex mode applies only when opted in | unit | pattern rule transforms names; literal default unchanged |
| AC-10 | permission-denied files skipped on apply | integration | protected files not renamed; reasons named in summary |
| AC-11 | collision aborts entire batch | unit + e2e | duplicate targets or existing names block preview and apply |
| AC-12 | stale preview aborts apply | integration + e2e | file changed after preview → apply blocked; must re-preview |
| AC-13 | apply matches preview names exactly | unit + e2e | post-apply names equal preview plan entries |
| AC-14 | apply summary lists renamed/skipped/blocked | unit + cli | summary includes counts and per-file reasons where applicable |
| AC-15 | zero matches reported, nothing changed | unit + cli | empty result message; no disk changes |
| AC-16 | hidden files excluded by default | unit | dot-prefixed files omitted from plan |

### Edge cases / error paths

- Invalid rule syntax → blocked with plain-language error (AC-04)
- Name collision within batch or on disk → entire batch blocked (AC-11)
- File deleted/renamed between preview and apply → stale abort (AC-12)
- Write permission denied on subset → skip those files, continue others (AC-10)
- Valid rule, zero matches → report no matches, no side effects (AC-15)
- Case-only rename on case-insensitive volume → two-phase rename succeeds (ADR-0003)

### Test data

- Seed strategy: pytest `tmp_path` directories with controlled file trees (flat, nested, hidden, read-only).
- Integration dependency: local filesystem via `tmp_path` — no external services.
- Cleanup boundary: per-test — `tmp_path` auto-tears down.

### NFR validation (load)

- Preview latency p95 ≤ 3000 ms for 1000 files → benchmark smoke in CI (optional gate in T11 follow-up).
- Apply throughput ≥ 100 files/s → benchmark smoke in CI (optional gate in T11 follow-up).
- Silent overwrite rate 0 → collision-abort invariant tests in unit + e2e suites.

### CI placement

- On every PR: unit, integration, CLI, e2e suites via existing GitHub Actions workflow.
- On schedule / pre-release: NFR benchmark smokes when added.
