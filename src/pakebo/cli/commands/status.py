"""PAKEBO platform status command."""

import typer

from pakebo.cli.output import (
    print_error,
    print_info,
    print_success,
    print_table,
    print_warning,
)
from pakebo.core.platform_manager import (
    PlatformStatus,
    get_platform_status,
)
from pakebo.deployment.compose_runner import ComposeExecutionError


def _format_platform_state(status: PlatformStatus) -> str:
    """Return a human-readable platform state."""
    labels = {
        "running": "[success]Running[/]",
        "partial": "[warning]Partially running[/]",
        "stopped": "[error]Stopped[/]",
        "degraded": "[error]Degraded[/]",
        "not_started": "[muted]Not started[/]",
    }
    return labels[status.state]


def _format_container_state(state: str) -> str:
    """Return a styled container state."""
    labels = {
        "running": "[success]Running[/]",
        "exited": "[error]Exited[/]",
        "created": "[warning]Created[/]",
        "restarting": "[warning]Restarting[/]",
        "paused": "[warning]Paused[/]",
        "dead": "[error]Dead[/]",
    }
    return labels.get(state, state.capitalize())


def status_command() -> None:
    """Display the current PAKEBO platform status."""
    print_info("Checking PAKEBO platform status...")

    try:
        status = get_platform_status()
    except ComposeExecutionError as exc:
        print_error(f"Unable to retrieve PAKEBO platform status: {exc}")
        raise typer.Exit(code=1) from exc

    print_info(f"Platform status: {_format_platform_state(status)}")

    if not status.containers:
        print_warning("No containers found for this PAKEBO project.")
        return

    rows = [
        (
            container.name,
            container.service,
            _format_container_state(container.state),
            container.health or "-",
            ", ".join(container.ports) or "-",
        )
        for container in status.containers
    ]

    print_table(
        title="PAKEBO Containers",
        columns=["Container", "Service", "State", "Health", "Ports"],
        rows=rows,
    )

    if status.state == "running":
        print_success("All PAKEBO containers are running.")
    elif status.state == "partial":
        print_info("Some PAKEBO containers are not running.")
    elif status.state == "stopped":
        print_error("No PAKEBO containers are running.")
    elif status.state == "degraded":
        print_warning(
            "Some PAKEBO containers require attention. Check their state and health."
        )
