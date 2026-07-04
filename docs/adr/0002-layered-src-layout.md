---
status: Accepted
owner: "Architect"
reviewers: ["Tech Lead"]
updated_at: "2026-07-04"
feature_size: "S"
ticket: "greenfield-foundation"
---

# 0002 — Organize code in a layered src/renamer layout

- **Status:** Accepted
- **Date:** 2026-07-04
- **Deciders:** Architect + project owner (survey foundation session)

## Context

The renamer CLI will grow rename rules, collision logic, filesystem adapters, and multiple subcommands. Without a fixed module layout, preview/apply/undo logic will tangle with Typer wiring and OS calls, making batch-rename harder to test and extend.

## Decision drivers

- batch-rename spec requires testable invariants (collision abort, preview/apply parity).
- Clear boundaries between user interface (cli), orchestration (app), business rules (domain), and IO (infra).
- pytest tests should target domain and app without spawning subprocesses for every case.

## Considered options

1. **Flat scripts** — single `renamer.py` file; fastest start, poor testability at scale.
2. **Layered `src/renamer/`** — `cli/`, `app/`, `domain/`, `infra/` packages with inward dependencies.
3. **Hexagonal with explicit ports package** — ports/adapters folders; heavier ceremony for size-S.

## Decision outcome

**Chosen:** Layered `src/renamer/` with cli → app → domain and infra called from app. Keeps dependency direction clear without a separate ports package until a second surface (API/GUI) forces it.

## Consequences

**Positive**
- Domain collision and rule logic unit-testable without filesystem mocks at the Typer layer.
- New subcommands slot into `cli/` without touching domain invariants.

**Negative**
- More folders than a one-file script for the initial scaffold.

**Neutral**
- Can extract explicit ports if a library SDK surface is added later.

## Links

- Spec: [[../features/batch-rename/spec.md]]
- SAD: pending — established at `design batch-rename`
- Related ADR: [[0001-use-python-typer-for-cli]]
