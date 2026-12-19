"""Main Typer application for the PAKEBO CLI."""

import typer

from pakebo.cli.branding import show_first_run_banner
from pakebo.cli.commands import register_commands
from pakebo.cli.commands.version import version_command
from pakebo.metadata import PAKEBO_DESCRIPTION, PAKEBO_NAME

app = typer.Typer(
    name=PAKEBO_NAME,
    help=PAKEBO_DESCRIPTION,
    no_args_is_help=True,
    rich_markup_mode="rich",
    pretty_exceptions_enable=False,
)


def version_callback(value: bool) -> None:
    """Display the version and exit when requested."""
    if value:
        version_command()
        raise typer.Exit()


@app.callback()
def main(
    ctx: typer.Context,
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        callback=version_callback,
        is_eager=True,
        help="Show PAKEBO version and exit.",
    ),
) -> None:
    """PAKEBO command-line interface."""
    if ctx.invoked_subcommand is not None and not ctx.resilient_parsing:
        show_first_run_banner()


register_commands(app)
