---
status: Accepted
owner: "Architect"
reviewers: ["Tech Lead"]
updated_at: "2026-07-04"
feature_size: "S"
ticket: "greenfield-foundation"
---

# 0001 — Use Python 3.12 with Typer and uv for the CLI

- **Status:** Accepted
- **Date:** 2026-07-04
- **Deciders:** Architect + project owner (survey foundation session)

## Context

Renamer is a greenfield cross-platform command-line tool for safe batch file renaming. The first feature (batch-rename) requires preview, apply, manifest persistence, and reverse apply with no server or database. A stack decision must be fixed before scaffolding so downstream design and implement share one toolchain.

## Decision drivers

- Cross-platform single-command distribution for Developers (macOS, Linux, Windows).
- Fast iteration for a size-S first feature (~1 week).
- Rich subcommand UX (preview, apply, undo) without building a CLI parser from scratch.
- No persistence layer beyond local JSON manifest files.

## Considered options

1. **Go + cobra** — single static binary, excellent cross-platform CLI ecosystem.
2. **Rust + clap** — maximum performance and safety, steeper learning curve and longer compile cycles.
3. **Python 3.12 + Typer + uv** — rapid development, strong CLI libraries, uv for fast deps and packaging.

## Decision outcome

**Chosen:** Python 3.12 + Typer + uv. The owner selected Python during survey; Typer provides declarative subcommands aligned with preview/apply/reverse flows; uv replaces slower legacy Python packaging workflows. Cross-platform distribution uses `uv build` / PyPI-style wheels or `pip install` until a frozen binary strategy is needed.

## Consequences

**Positive**
- Fast scaffold and feature delivery for a size-S CLI.
- Typer integrates type hints and help text for Developer-facing commands.
- uv gives reproducible lockfile and simple CI commands.

**Negative**
- Requires Python runtime on target machines unless later packaged with PyInstaller/shiv.
- Sequential filesystem operations may need profiling to hit throughput NFRs.

**Neutral**
- Migration to Go/Rust later would be a rewrite; acceptable for v1 validation.

## Links

- Spec: [[../features/batch-rename/spec.md]]
- SAD: pending — established at `design batch-rename`
- Related ADR: [[0002-layered-src-layout]], [[0003-file-based-manifest-storage]]
