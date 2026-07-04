"""Typer CLI entrypoint."""

import typer

from renamer import __version__
from renamer.cli.commands.batch import batch_app

app = typer.Typer(
    name="renamer",
    help="Safe batch file renaming from the command line.",
    no_args_is_help=True,
)

app.add_typer(batch_app)


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(
        False,
        "--version",
        help="Print version and exit.",
        is_eager=True,
    ),
    verbose: bool = typer.Option(False, "--verbose", help="Extra progress on stderr."),
) -> None:
    """Renamer CLI — preview, apply, and reverse batch renames."""
    if version:
        typer.echo(__version__)
        raise typer.Exit(code=0)
    ctx.obj = {"verbose": verbose}


if __name__ == "__main__":
    app()
