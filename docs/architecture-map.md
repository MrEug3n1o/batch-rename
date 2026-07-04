---
status: current
mode: greenfield-bootstrap
updated_at: "2026-07-04"
reflects_commit: "scaffold-impl"
language: "python 3.12"
build_cmd: "uv sync && uv build"
test_cmd: "uv run pytest"
lint_cmd: "uv run ruff check . && uv run ruff format --check ."
migration_tool: ""
frontend: ""
---

# Architecture map — renamer

> **Target foundation** (greenfield-bootstrap) — what `implement` will scaffold. Becomes the
> current reference once the skeleton lands. First feature: [batch-rename](./features/batch-rename/).

## Stack

- Language / runtime: Python 3.12+ (`pyproject.toml` — ADR-0001)
- CLI framework: Typer (`src/renamer/cli/` — ADR-0001)
- Package / deps: uv (`pyproject.toml`, `uv.lock`)
- Build / test / lint: `uv sync && uv build` · `uv run pytest` · `uv run ruff check .`
- Persistence: file-based JSON manifests — no database (ADR-0003)

## C4 — system as it is

```mermaid
C4Container
    title Target containers — renamer
    Person(dev, "Developer", "Runs batch rename on local files")
    Container(cli, "renamer CLI", "Python / Typer", "Preview apply and reverse rename batches")
    System_Ext(fs, "Local filesystem", "Source files and manifest JSON storage")
    Rel(dev, cli, "Invokes commands")
    Rel(cli, fs, "Reads and writes files and manifests")
```

## Module inventory

| Module | Path | Layers | Wired at | Responsibility |
|---|---|---|---|---|
| cli | `src/renamer/cli/` | ports | `src/renamer/cli/main.py` | Typer app, subcommands, user-facing messages |
| app | `src/renamer/app/` | application | `src/renamer/app/` | Use cases: preview, apply, reverse apply |
| domain | `src/renamer/domain/` | domain | `src/renamer/domain/` | Rename rules, collision detection, batch invariants |
| infra | `src/renamer/infra/` | infrastructure | `src/renamer/infra/` | Filesystem access, manifest read/write |

## Conventions (cited — the rules a new feature must match)

- **Module wiring / registration:** Typer subcommands register in `cli/main.py` and delegate to app services — `src/renamer/cli/main.py` (scaffold target)
- **Error handling:** domain raises typed exceptions; cli maps to plain-language exit messages — `src/renamer/domain/errors.py` (scaffold target)
- **IDs:** manifest IDs are time-sortable UUIDs (uuid7 or uuid4 until uuid7 available) — ADR-0003
- **Persistence / storage:** manifests as JSON files under configurable directory default `~/.renamer/manifests/` — `src/renamer/infra/manifest_store.py` (scaffold target)
- **Migrations:** N/A — no database; manifest schema version field in JSON if shape evolves
- **Tests:** pytest unit tests mirror `src/renamer/` under `tests/`; integration tests use `tmp_path` fixture for real filesystem — `tests/` (scaffold target)
- **Inter-module communication:** direct calls inward (cli → app → domain; infra implements ports used by app) — layered imports, no circular deps

## Datastores

| Store | Engine | Accessed via | Notes |
|---|---|---|---|
| Rename manifests | JSON files on local disk | `infra/manifest_store.py` | One file per apply; used for reverse apply |
| Source files | OS filesystem | `infra/filesystem.py` | Read/write via pathlib; no content mutation |

## Frontend / UI foundation

<!-- N/A: no frontend — CLI-only product per batch-rename spec -->

## Where things live / closest precedents

- A new CLI command → add Typer command in `src/renamer/cli/`, service in `src/renamer/app/`, domain logic in `src/renamer/domain/`.
- A new rename rule type → extend `src/renamer/domain/rules/` and wire through preview/apply services.
- First feature to implement → [batch-rename](./features/batch-rename/spec.md) (preview, apply, manifest, reverse).

## Constraints & known tech-debt

- Cross-platform filesystem semantics (case sensitivity, forbidden characters) must be handled in domain — platform differences are a first-class concern for batch-rename.
- Python GIL limits parallel rename throughput; acceptable for v1 per spec NFR (≥100 files/s on SSD is achievable with sequential renames).
- No network surface in v1 — security boundary is OS file permissions only.

## Reconciliation with the authored architecture doc

No authored architecture doc; this map is the reference. Aligns with [batch-rename spec](./features/batch-rename/spec.md) (command-line only, manifest-based undo, no database).

## Foundational ADRs

| ADR | Decision |
|---|---|
| [0001](./adr/0001-use-python-typer-for-cli.md) | Python 3.12 + Typer + uv |
| [0002](./adr/0002-layered-src-layout.md) | Layered `src/renamer/` module structure |
| [0003](./adr/0003-file-based-manifest-storage.md) | JSON manifest files, no database |
