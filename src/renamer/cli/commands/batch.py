"""Batch rename CLI commands."""

from __future__ import annotations

import json
import sys
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Any

import typer

from renamer.app.apply_service import ApplyService
from renamer.app.preview_service import PreviewService
from renamer.app.reverse_service import ReverseService
from renamer.domain.errors import (
    CollisionError,
    InvalidPathError,
    InvalidRuleError,
    NoMatchesInfo,
    PreviewStaleError,
    RenamerError,
    SnapshotRequiredError,
)
from renamer.domain.rules.literal import LiteralReplaceRule
from renamer.domain.rules.numbering import NumberingRule
from renamer.infra.manifest_store import ManifestStore
from renamer.infra.preview_store import PreviewStore

batch_app = typer.Typer(help="Preview, apply, and undo batch file renames.")


class OutputFormat(StrEnum):
    table = "table"
    json = "json"


def _format_option(
    format: Annotated[
        OutputFormat,
        typer.Option("--format", help="Output format: table or json."),
    ] = OutputFormat.table,
) -> OutputFormat:
    return format


def _stores_from_env() -> tuple[PreviewStore, ManifestStore]:
    import os

    preview_root = os.environ.get("RENAMER_PREVIEW_DIR")
    manifest_root = os.environ.get("RENAMER_MANIFEST_DIR")
    preview = PreviewStore(Path(preview_root)) if preview_root else PreviewStore.default()
    manifest = ManifestStore(Path(manifest_root)) if manifest_root else ManifestStore.default()
    return preview, manifest


def _emit_error(err: RenamerError, fmt: OutputFormat) -> None:
    payload = {"code": err.code, "message": err.message, "details": err.details}
    if fmt == OutputFormat.json:
        typer.echo(json.dumps(payload, indent=2))
    else:
        typer.echo(err.message, err=True)
    usage_errors = {"batch.invalid_rule", "batch.invalid_path", "batch.snapshot_required"}
    code = 2 if err.code in usage_errors else 1
    raise typer.Exit(code=code)


def _build_rule(
    find: str | None,
    replace: str | None,
    number_template: str | None,
    use_regex: bool,
) -> LiteralReplaceRule | NumberingRule:
    if number_template:
        return NumberingRule(template=number_template)
    if find is not None:
        return LiteralReplaceRule(find=find, replace=replace or "", use_regex=use_regex)
    raise InvalidRuleError(
        "A rename rule is required — use --find/--replace or --number-template"
    )


@batch_app.command("preview")
def preview_cmd(
    path: Annotated[Path, typer.Argument(help="Root folder for the rename batch.")],
    find: Annotated[str | None, typer.Option("--find", help="Literal or regex find text.")] = None,
    replace: Annotated[str | None, typer.Option("--replace", help="Replacement text.")] = None,
    number_template: Annotated[
        str | None, typer.Option("--number-template", help="Numbering template, e.g. {n:03}.")
    ] = None,
    use_regex: Annotated[bool, typer.Option("--regex", help="Interpret --find as regex.")] = False,
    recursive: Annotated[
        bool, typer.Option("--recursive/--no-recursive", help="Include subfolders.")
    ] = True,
    include_hidden: Annotated[
        bool, typer.Option("--include-hidden", help="Include dot-prefixed files.")
    ] = False,
    fmt: OutputFormat = typer.Option(OutputFormat.table, "--format"),
) -> None:
    """Preview a batch rename without changing files on disk."""
    preview_store, _ = _stores_from_env()
    service = PreviewService(preview_store=preview_store)
    try:
        rule = _build_rule(find, replace, number_template, use_regex)
        rules_meta: dict[str, Any] = {}
        if number_template:
            rules_meta["number_template"] = number_template
        elif find is not None:
            rules_meta = {"find": find, "replace": replace or "", "regex": use_regex}

        result = service.preview(
            path,
            rule,
            recursive=recursive,
            include_hidden=include_hidden,
            rules_meta=rules_meta,
        )
    except NoMatchesInfo as exc:
        if fmt == OutputFormat.json:
            typer.echo(json.dumps({"matched_count": 0, "message": exc.message}, indent=2))
        else:
            typer.echo(exc.message)
        raise typer.Exit(code=0) from exc
    except (InvalidRuleError, InvalidPathError, CollisionError) as exc:
        _emit_error(exc, fmt)

    if fmt == OutputFormat.json:
        typer.echo(
            json.dumps(
                {
                    "snapshot_id": result.snapshot_id,
                    "matched_count": result.matched_count,
                    "entries": list(result.entries),
                },
                indent=2,
            )
        )
        return

    typer.echo(f"Preview snapshot: {result.snapshot_id}")
    typer.echo(f"Matched: {result.matched_count} files\n")
    for entry in result.entries:
        typer.echo(f"  {entry['old_name']}  ->  {entry['new_name']}")


@batch_app.command("apply")
def apply_cmd(
    snapshot: Annotated[
        str | None, typer.Option("--snapshot", help="Preview snapshot id to apply.")
    ] = None,
    yes: Annotated[bool, typer.Option("--yes", help="Skip interactive confirm.")] = False,
    fmt: OutputFormat = typer.Option(OutputFormat.table, "--format"),
) -> None:
    """Apply a previewed batch rename."""
    preview_store, manifest_store = _stores_from_env()
    service = ApplyService(preview_store=preview_store, manifest_store=manifest_store)

    if not yes and sys.stdin.isatty():
        confirmed = typer.confirm("Apply the previewed rename batch?")
        if not confirmed:
            raise typer.Exit(code=0)

    try:
        summary = service.apply(snapshot)
    except (PreviewStaleError, SnapshotRequiredError, RenamerError) as exc:
        _emit_error(exc, fmt)

    if fmt == OutputFormat.json:
        typer.echo(
            json.dumps(
                {
                    "snapshot_id": summary.snapshot_id,
                    "manifest_id": summary.manifest_id,
                    "renamed": list(summary.renamed),
                    "skipped": list(summary.skipped),
                    "blocked": list(summary.blocked),
                },
                indent=2,
            )
        )
        return

    typer.echo(f"Applied snapshot: {summary.snapshot_id}")
    typer.echo(
        f"Renamed: {len(summary.renamed)}  "
        f"Skipped: {len(summary.skipped)}  "
        f"Blocked: {len(summary.blocked)}"
    )
    if summary.manifest_id:
        typer.echo(f"Manifest: {summary.manifest_id}\n")
    for item in summary.renamed:
        typer.echo(f"  {item['old_name']}  ->  {item['new_name']}  [renamed]")
    for item in summary.skipped:
        reason = item.get("reason", "skipped")
        typer.echo(f"  {item['old_name']}  ->  {item['new_name']}  [skipped: {reason}]")
    for item in summary.blocked:
        reason = item.get("reason", "blocked")
        typer.echo(f"  {item['old_name']}  ->  {item['new_name']}  [blocked: {reason}]")


@batch_app.command("undo")
def undo_cmd(
    manifest: Annotated[
        str | None, typer.Option("--manifest", help="Manifest id to reverse.")
    ] = None,
    yes: Annotated[bool, typer.Option("--yes", help="Skip interactive confirm.")] = False,
) -> None:
    """Restore original names from a rename manifest."""
    _, manifest_store = _stores_from_env()
    service = ReverseService(manifest_store=manifest_store)

    if not yes and sys.stdin.isatty():
        confirmed = typer.confirm("Reverse the rename batch from manifest?")
        if not confirmed:
            raise typer.Exit(code=0)

    try:
        summary = service.undo(manifest)
    except RenamerError as exc:
        _emit_error(exc, OutputFormat.table)

    typer.echo(
        f"Restored: {summary.restored_count} files from manifest {summary.manifest_id}"
    )
