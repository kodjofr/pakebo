"""Command registration for the PAKEBO CLI."""

import typer

from pakebo.cli.commands.doctor import doctor_command
from pakebo.cli.commands.down import down_command
from pakebo.cli.commands.init import init_command
from pakebo.cli.commands.profile import profile_app
from pakebo.cli.commands.status import status_command
from pakebo.cli.commands.up import up_command
from pakebo.cli.commands.validate import validate_config_command
from pakebo.cli.commands.version import version_command


def register_commands(app: typer.Typer) -> None:
    """Register all available PAKEBO CLI commands."""
    app.command(name="version")(version_command)
    app.command(name="validate")(validate_config_command)
    app.command(name="init")(init_command)
    app.command(name="up")(up_command)
    app.command(name="down")(down_command)
    app.add_typer(profile_app, name="profile")
    app.command(name="status")(status_command)
    app.command(name="doctor")(doctor_command)
