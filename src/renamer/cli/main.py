"""Typer CLI entrypoint."""

import typer

from renamer.cli.commands.batch import batch_app

app = typer.Typer(
    name="renamer",
    help="Safe batch file renaming from the command line.",
    no_args_is_help=True,
)

app.add_typer(batch_app)


@app.callback()
def main() -> None:
    """Renamer CLI — preview, apply, and reverse batch renames."""


if __name__ == "__main__":
    app()
