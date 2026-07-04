# renamer

Safe batch file renaming from the command line.

## Stack

- Python 3.12+
- Typer (CLI)
- uv (dependencies and packaging) — fallback: `pip install -e ".[dev]"`

## Layout

```
src/renamer/
  cli/       Typer commands and user-facing messages
  app/       Use cases (preview, apply, reverse apply)
  domain/    Rename rules, collision detection, invariants
  infra/     Filesystem and manifest persistence
tests/       pytest mirrors src layout
```

## Commands

```bash
# Preferred (uv)
uv sync --all-extras
uv run pytest
uv run ruff check . && uv run ruff format --check .
uv run renamer --help

# Fallback (pip)
python3 -m pip install -e ".[dev]"
python3 -m pytest
python3 -m ruff check . && python3 -m ruff format --check .
python3 -m renamer.cli.main --help
```

## Conventions

- **Layering:** `cli → app → domain`; `infra` is called from `app`. No circular imports.
- **Errors:** domain raises typed exceptions in `domain/errors.py`; CLI maps them to plain messages.
- **Manifests:** JSON files under configurable root (default `~/.renamer/manifests/`). See `infra/manifest_store.py`.
- **Tests:** pytest with `tmp_path` for filesystem integration; unit tests avoid subprocess where possible.

## First feature

See `docs/features/batch-rename/spec.md` and `docs/architecture-map.md`.
