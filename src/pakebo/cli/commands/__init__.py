"""Command registration for the PAKEBO CLI."""

import typer

from pakebo.cli.commands.init import init_command
from pakebo.cli.commands.validate import validate_config_command
from pakebo.cli.commands.version import version_command


def register_commands(app: typer.Typer) -> None:
    """Register all available PAKEBO CLI commands."""
    app.command(name="version")(version_command)
    app.command(name="validate")(validate_config_command)
    app.command(name="init")(init_command)
