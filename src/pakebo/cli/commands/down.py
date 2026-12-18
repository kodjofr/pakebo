"""PAKEBO platform shutdown command."""

import typer

from pakebo.cli.output import print_error, print_info, print_success
from pakebo.core.platform_manager import stop_platform
from pakebo.deployment.compose_runner import ComposeExecutionError


def down_command() -> None:
    """Stop the PAKEBO platform."""
    print_info("Stopping PAKEBO platform...")

    try:
        stop_platform()

    except ComposeExecutionError as exc:
        print_error(f"Unable to stop PAKEBO platform: {exc}")
        raise typer.Exit(code=1) from exc

    print_success("PAKEBO platform stopped successfully.")
