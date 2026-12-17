"""PAKEBO version command."""

from pakebo.cli.console import console
from pakebo.metadata import PAKEBO_NAME, PAKEBO_VERSION


def version_command() -> None:
    """Display PAKEBO version."""
    console.print(f"[brand]{PAKEBO_NAME.upper()}[/] [muted]v{PAKEBO_VERSION}[/]")
