---
status: Draft
owner: "Architect"
reviewers: ["Tech Lead"]
updated_at: "2026-07-04"
feature_size: "S"
target_surfaces: ["cli"]
sequences_updated_at: "2026-07-04"
---

# Software Architecture Document — batch-rename

<!-- Arc42 12 sections. C4 Context in §3, C4 Container in §5. -->

## 1. Introduction and goals

**Intent.** batch-rename adds safe batch file renaming to the renamer CLI: Developers preview proposed name changes, confirm, apply renames atomically per batch policy, persist a rename manifest for reverse apply, and receive plain-language errors when rules, collisions, permissions, or stale previews block progress. The feature extends the existing layered Python scaffold without introducing a server, database, or GUI.

**Top-3 quality goals (1-liners; full scenarios in §10):**

1. **Safety** — zero silent overwrites; collision abort enforced before any rename on disk.
2. **Predictability** — preview and apply compute identical target names (preview/apply parity).
3. **Recoverability** — every successful apply writes a durable rename manifest enabling reverse apply.

**Stakeholders.**

| Role | Interest | Sign-off owner? |
|---|---|---|
| Developer | Runs preview, apply, undo on local folders | No |
| Tech Lead | SAD approval, convention compliance | Yes |

<!-- Decision overrides (¶4) — populated by critic resolution loop if needed. -->

## 2. Constraints

**Technical.**
- Python 3.12+, Typer, uv — per repo [`docs/architecture-map.md`](../../architecture-map.md) and repo ADRs [`docs/adr/0001`](../../adr/0001-use-python-typer-for-cli.md)–[`0003`](../../adr/0003-file-based-manifest-storage.md) (foundation stack).
- Layered packages: `cli → app → domain`; `infra` called from `app` — repo ADR-0002.
- JSON rename manifests on local disk — repo ADR-0003; no database.
- Filename-only mutations; OS filesystem via `pathlib` in `infra/filesystem.py`.

**Organisational.**
- Feature size S; ~1 week main implementation per classify-size.
- Single Developer-facing CLI surface; no separate frontend team.

**Conventions.**
- `CLAUDE.md` + architecture-map: typed domain errors, pytest mirror layout, ruff gate.
- Typer subcommands registered in `src/renamer/cli/main.py`.

**Regulatory / external.**
- Internal data classification; OS permissions gate writes (spec §6.1). No network surface in v1.

## 3. Context and scope

batch-rename helps Developers normalize large export folders from the terminal. The Developer selects a root folder, defines rename rules and scope, previews old→new pairs, confirms apply, and may reverse apply using a persisted manifest. Trust boundary: the tool never elevates privileges; it only operates on paths the Developer can already access under the declared folder scope.

<!-- brownfield: reads docs/architecture-map.md (reflects scaffold-impl); extends src/renamer/{cli,app,domain,infra} -->

**External systems (in / out):**

| Actor or system | Type | Interaction |
|---|---|---|
| Developer | Person | Invokes CLI subcommands |
| Local filesystem | System (external) | Source files read/rename; manifest JSON read/write |
| Rename manifest store | System (internal persistence) | JSON files under configurable root (default `~/.renamer/manifests/`) |

**C4 Context (L1):**

```mermaid
C4Context
    title batch-rename — System Context

    Person(developer, "Developer", "Previews and applies batch renames")
    System(renamer, "renamer CLI", "batch-rename commands inside the CLI")
    System_Ext(fs, "Local filesystem", "Files and folders under chosen root")
    System_Ext(manifests, "Manifest store", "JSON rename manifests on disk")

    Rel(developer, renamer, "Runs preview, apply, undo", "CLI")
    Rel(renamer, fs, "Lists and renames files", "OS APIs")
    Rel(renamer, manifests, "Writes and reads manifests", "JSON files")
```

## 4. Solution strategy

**Target surface:** `cli` — Typer subcommands `preview`, `apply`, `undo` (and flags for scope/rules).

**Top strategic choices:**

1. **Single RenamePlan pipeline in domain** — matching, rule application, collision detection, and hidden-file filtering produce one immutable `RenamePlan` value. Preview renders it; apply executes it. Ensures CONTEXT invariant and AC-13. → feature [ADR-0001](./adr/0001-compute-preview-and-apply-from-one-renameplan-pipeline.md).

2. **Persisted preview snapshot between preview and apply** — preview writes a snapshot file (plan fingerprint + pairs + scope metadata). Apply loads and validates freshness against the filesystem before renaming. Supports AC-12 stale-batch abort. → feature [ADR-0002](./adr/0002-persist-preview-snapshot-for-stale-detection.md).

3. **Whole-batch abort on name collision** — if any collision exists, preview shows error and apply is blocked; no partial rename on collision, no auto-suffix (spec non-goal). Permission-denied files may be skipped while others rename per AC-10 — distinct from collision policy.

4. **Two-phase rename on case-insensitive volumes** — when a case-only or clashing rename requires it, use a temporary intermediate name before final target to avoid silent no-ops or overwrites on macOS/Windows default volumes. → feature [ADR-0003](./adr/0003-use-two-phase-rename-on-case-insensitive-filesystems.md).

5. **Layered module placement** — `domain/rules/` (literal, pattern, numbering), `domain/plan.py`, `app/preview_service.py`, `app/apply_service.py`, `app/reverse_service.py`, `infra/filesystem.py`, `cli/commands/batch.py`.

## 5. Building block view

The feature extends the existing layered CLI scaffold: Typer commands parse input and render output; app services orchestrate; domain holds rename logic and invariants; infra performs filesystem and manifest I/O.

**Internal decomposition:**

```
src/renamer/
├── cli/
│   ├── main.py              # registers batch commands
│   └── commands/batch.py    # preview, apply, undo
├── app/
│   ├── preview_service.py
│   ├── apply_service.py
│   └── reverse_service.py
├── domain/
│   ├── plan.py              # RenamePlan builder
│   ├── rules/               # literal, pattern, numbering
│   ├── scope.py             # recursive / flat, hidden filter
│   └── errors.py            # typed exceptions
└── infra/
    ├── filesystem.py        # list, rename, permission checks
    ├── manifest_store.py    # existing scaffold
    └── preview_store.py     # snapshot read/write
```

**C4 Container (L2):**

```mermaid
C4Container
    title batch-rename — Containers

    Person(developer, "Developer")

    Container_Boundary(renamer, "renamer CLI") {
        Container(cli, "CLI commands", "Python / Typer", "preview, apply, undo")
        Container(app, "Application services", "Python", "Orchestrates use cases")
        Container(domain, "Domain", "Python", "RenamePlan, rules, collisions")
        Container(infra, "Infrastructure", "Python", "Filesystem and snapshot I/O")
    }

    System_Ext(fs, "Local filesystem", "Source files")
    System_Ext(manifests, "Manifest JSON files", "Undo history")

    Rel(developer, cli, "Invokes commands", "CLI")
    Rel(cli, app, "Delegates")
    Rel(app, domain, "Builds plan")
    Rel(app, infra, "Reads/writes files")
    Rel(infra, fs, "Renames files")
    Rel(infra, manifests, "Persists manifests and snapshots")
```

## 6. Runtime view

Runtime flows use **generic participants** only: `<client>` (CLI), `<service>` (application + domain orchestration), `<data-store>` (preview snapshots and rename manifests), `<external-system>` (local filesystem). Sync CLI flows throughout.

### AC and user-story coverage

| ID | Shown in |
|---|---|
| US-01 | Flow 1 |
| US-02 | Flow 2 |
| US-03, US-04, US-06, US-07, US-09 | Flow 1 (rule, numbering, scope, pattern, hidden branches) |
| US-05 | Flow 3 |
| US-08 | Flow 2 (summary step) |
| AC-01 | Flow 1 happy path |
| AC-02, AC-03, AC-13, AC-14 | Flow 2 |
| AC-04, AC-15 | Flow 1 alt branches |
| AC-05, AC-07, AC-08, AC-09, AC-16 | Flow 1 (numbering, recursive, flat, pattern, hidden in plan build) |
| AC-06 | Flow 3 |
| AC-10 | Flow 2 permission alt |
| AC-11 | Flow 1 collision alt |
| AC-12 | Flow 2 stale alt |

### Flow 1: Preview batch rename plan

Developer requests a read-only preview: `<service>` builds a RenamePlan (scope, rules, hidden-file filter), persists a preview snapshot to `<data-store>`, and returns old→new pairs without touching `<external-system>` file names.

```mermaid
sequenceDiagram
    autonumber
    actor Developer
    participant C as client
    participant S as service
    participant D as data-store
    participant X as external-system

    Note over Developer,C: Precondition: valid folder scope and rename rule
    Developer->>C: request preview
    C->>S: build preview plan
    S->>X: list files in scope
    X-->>S: file paths
    Note over S: apply rules numbering pattern scope hidden filter
    alt name collision detected
        S-->>C: collision message batch blocked
        C-->>Developer: no files changed
    else invalid rule syntax
        S-->>C: plain language rule error
        C-->>Developer: operation blocked
    else zero files matched
        S-->>C: no matches message
        C-->>Developer: nothing changed
    else plan is valid
        S->>D: write preview snapshot
        Note over S,D: persists preview snapshot entity
        D-->>S: snapshot stored
        S-->>C: old to new pair list
        C-->>Developer: preview output unchanged on disk
    end
    Note over Developer,C: Postcondition: disk unchanged snapshot stored on success
```

### Flow 2: Apply confirmed batch rename

Developer confirms apply from a prior preview snapshot. `<service>` validates snapshot freshness against `<external-system>`, executes renames, writes rename manifest to `<data-store>`, and prints a summary.

```mermaid
sequenceDiagram
    autonumber
    actor Developer
    participant C as client
    participant S as service
    participant D as data-store
    participant X as external-system

    Note over Developer,C: Precondition: preview snapshot exists Developer confirms apply
    Developer->>C: confirm apply
    C->>S: apply from snapshot
    S->>D: load preview snapshot
    D-->>S: snapshot plan pairs
    S->>X: verify sources match snapshot
    alt preview stale filesystem changed
        S-->>C: preview no longer valid
        C-->>Developer: apply aborted no renames
    else sources valid
        loop each planned rename
            S->>X: rename file
            alt write permission denied
                X-->>S: permission error
                Note over S: skip file record blocked reason
            else rename succeeds
                X-->>S: renamed
            end
        end
        S->>D: write rename manifest
        Note over S,D: persists rename manifest entity
        D-->>S: manifest stored
        S-->>C: summary renamed skipped blocked
        C-->>Developer: apply result matches preview pairs
    end
    Note over Developer,C: Postcondition: manifest on success names match preview
```

### Flow 3: Reverse apply from manifest

Developer requests undo for a prior apply. `<service>` loads rename manifest from `<data-store>`, builds inverse plan, restores names on `<external-system>`.

```mermaid
sequenceDiagram
    autonumber
    actor Developer
    participant C as client
    participant S as service
    participant D as data-store
    participant X as external-system

    Note over Developer,C: Precondition: rename manifest exists from prior apply
    Developer->>C: request undo
    C->>S: reverse apply
    S->>D: read rename manifest
    D-->>S: old to new pairs
    S->>S: build inverse rename plan
    loop each manifest entry
        S->>X: restore original name
        X-->>S: restored or error
    end
    S-->>C: restored count summary
    C-->>Developer: reverse apply complete
    Note over Developer,C: Postcondition: files restored per manifest
```

### Flags for downstream stages

- **data-model:** No relational schema change — snapshots and manifests are JSON files on disk (non-runtime persistence only).
- **api:** New CLI commands `preview`, `apply`, `undo` need contract documentation at the `api` stage.


## 7. Deployment view

<!-- N/A: single CLI binary distributed via uv/pip; no new deployment unit or infra change beyond existing CI -->

The batch-rename feature ships as part of the `renamer` CLI package. No server, container, or cloud resources. CI runs existing GitHub Actions workflow (uv sync, pytest, ruff, build).

## 8. Crosscutting concepts

| Concept | Convention | Where defined |
|---|---|---|
| Logging | stderr for user-facing progress; no secrets in logs | CLAUDE.md |
| Authentication | N/A — local OS permissions only | spec §6.1 |
| Error handling | Domain typed exceptions → CLI plain messages | `domain/errors.py`, architecture-map |
| ID strategy | UUID manifest ids; snapshot ids uuid4 | repo ADR-0003; feature ADR-0002 |
| Internationalisation | English CLI messages in v1 | spec scope |
| Observability | Post-apply summary to stdout; optional verbose flag | AC-14 |
| Events | N/A — synchronous CLI only | — |

## 9. Architecture decisions

| # | Title | Status | Section |
|---|---|---|---|
| 0001 | Compute preview and apply from one RenamePlan pipeline | Accepted | §4 |
| 0002 | Persist preview snapshot for stale detection before apply | Accepted | §4 |
| 0003 | Use two-phase rename on case-insensitive filesystems | Accepted | §4 |

ADR files live under `docs/features/batch-rename/adr/`.

## 10. Quality requirements

**QG-1. Safety (zero silent overwrites)**
- **When:** any preview or apply would cause a name collision
- **Then:** the entire rename batch is blocked and the Developer is told a collision was detected; silent overwrite rate 0 per release
- **How verify:** collision-abort invariant tests in CI (spec §6 NFR)

**QG-2. Predictability (preview/apply parity)**
- **When:** a Developer confirms apply immediately after preview with no filesystem changes
- **Then:** each file is renamed to exactly the name shown in preview; preview latency p95 ≤ 3000 ms for 1000 matched files
- **How verify:** integration test comparing preview pairs to post-apply names; benchmark smoke in CI

**QG-3. Recoverability and throughput**
- **When:** apply succeeds or Developer requests undo
- **Then:** a rename manifest is persisted; reverse apply restores originals; apply throughput ≥ 100 files/s on local SSD
- **How verify:** manifest round-trip tests; apply benchmark smoke in CI

**QG-4. Concurrent local access (stale preview)**
- **When:** a Developer confirms apply after a matched file was deleted or renamed on disk since preview
- **Then:** apply aborts for the stale batch and tells the Developer the preview is no longer valid and must be regenerated; apply aborts if preview inputs changed
- **How verify:** integration test simulating file delete between preview and apply (spec §6 NFR)

## 11. Risks and technical debt

| Risk / debt | Severity | Mitigation | Owner |
|---|---|---|---|
| Case-insensitive filesystem edge cases | Medium | Feature ADR-0003 two-phase rename; platform-specific tests in CI matrix | Tech Lead |
| Cloud-sync folders locking files mid-batch | Medium | Report blocked files in summary; document limitation in CLI help | Tech Lead |
| Preview snapshot orphaned on crash | Low | TTL cleanup in future; v1 stores in temp dir with session id | Tech Lead |
| Python GIL limits parallel renames | Low | Sequential renames acceptable for v1 NFR | Tech Lead |

**Accepted debt (acceptable in v1, plan to fix later):**
- No interactive TUI live filter — CLI flags only per spec non-goals for GUI.
- Manifest query/search across history deferred — file-per-apply sufficient for undo.

## 12. Glossary

| Term | Meaning |
|---|---|
| Apply | Irreversible rename execution for a confirmed batch |
| Collision | Two sources map to same target or target already exists |
| Developer | CLI operator (from CONTEXT) |
| Hidden file | Dot-prefixed or built-in excluded file |
| Preview | Read-only old→new listing before apply |
| Preview snapshot | Persisted plan fingerprint and pairs between preview and apply |
| Rename batch | Files matched by scope and rules for one operation |
| Rename manifest | JSON old→new pairs after successful apply |
| Rename rule | Literal, pattern, or numbering transform on filenames |
| RenamePlan | Immutable domain value of matched files and proposed names |
| Reverse apply | Restore names from a rename manifest |
