# Tracker — _scaffold

> Status of every task in the scaffold epic. States: `todo` · `in_progress` · `blocked` · `review` · `done`.

| # | Task | Layer | Owner | Estimate | Blocked by | Status |
|---|---|---|---|---|---|---|
| S1 | Create pyproject.toml, uv lockfile, and src/renamer package layout with CLI entrypoint | scaffold | implement | S | — | done |
| S2 | Wire pytest harness and smoke test | scaffold | implement | S | S1 | done |
| S3 | Set up manifest storage directory layout and read/write smoke test | scaffold | implement | S | S1 | done |
| S4 | Add GitHub Actions CI workflow (sync, test, lint) | scaffold | implement | S | S2 | done |
| S5 | Write CLAUDE.md from foundation conventions | scaffold | implement | S | S1 | done |

**Total:** 5 tasks, ~1 person-day.

**Gate:** pytest 11 passed · ruff clean · `uv.lock` present · `uv run renamer --help` OK
