"""PAKEBO platform startup command."""

import typer

from pakebo.cli.output import print_error, print_info, print_success
from pakebo.core.platform_manager import start_platform
from pakebo.deployment.compose_runner import ComposeExecutionError


def up_command() -> None:
    """Start the PAKEBO platform."""
    print_info("Starting PAKEBO platform...")

    try:
        start_platform()

    except ComposeExecutionError as exc:
        print_error(f"Unable to start PAKEBO platform: {exc}")
        raise typer.Exit(code=1) from exc

    print_success("PAKEBO platform started successfully.")
