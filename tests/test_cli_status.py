"""Tests for the PAKEBO status CLI command."""

from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from pakebo.cli.commands.status import status_command
from pakebo.core.platform_manager import PlatformStatus
from pakebo.deployment.compose_runner import (
    ComposeExecutionError,
    ContainerStatus,
)
from pakebo.main import app

runner = CliRunner()


def make_container(
    name: str,
    state: str,
    health: str | None = None,
    ports: tuple[str, ...] = (),
) -> ContainerStatus:
    """Build a container status for CLI tests."""
    return ContainerStatus(
        id=f"id-{name}",
        name=name,
        service=name,
        state=state,
        health=health,
        ports=ports,
    )


def test_status_command_displays_running_platform() -> None:
    status = PlatformStatus(
        containers=(
            make_container("minio", "running", "healthy", ("9000->9000/tcp",)),
            make_container("postgres", "running"),
        )
    )

    with patch(
        "pakebo.cli.commands.status.get_platform_status",
        return_value=status,
    ):
        result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert "Platform status" in result.output
    assert "Running" in result.output
    assert "minio" in result.output
    assert "postgres" in result.output
    assert "9000->9000/tcp" in result.output
    assert "All PAKEBO containers are running" in result.output


def test_status_command_displays_partial_platform() -> None:
    status = PlatformStatus(
        containers=(
            make_container("minio", "running"),
            make_container("postgres", "exited"),
        )
    )

    with patch(
        "pakebo.cli.commands.status.get_platform_status",
        return_value=status,
    ):
        result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert "Partially running" in result.output
    assert "Some PAKEBO containers are not running" in result.output


def test_status_command_displays_stopped_platform() -> None:
    status = PlatformStatus(containers=(make_container("minio", "exited"),))

    with patch(
        "pakebo.cli.commands.status.get_platform_status",
        return_value=status,
    ):
        result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert "Stopped" in result.output
    assert "No PAKEBO containers are running" in result.output


def test_status_command_handles_platform_without_containers() -> None:
    status = PlatformStatus(containers=())

    with patch(
        "pakebo.cli.commands.status.get_platform_status",
        return_value=status,
    ):
        result = runner.invoke(app, ["status"])

    assert result.exit_code == 0
    assert "Not started" in result.output
    assert "No containers found" in result.output


def test_status_command_handles_compose_execution_error() -> None:
    with patch(
        "pakebo.cli.commands.status.get_platform_status",
        side_effect=ComposeExecutionError("Docker is unavailable."),
    ):
        result = runner.invoke(app, ["status"])

    assert result.exit_code == 1
    assert "Unable to retrieve PAKEBO platform status" in result.output
    assert "Docker is unavailable" in result.output


def test_status_command_displays_degraded_platform(
    capsys: pytest.CaptureFixture[str],
) -> None:
    containers = (
        ContainerStatus(
            id="container-1",
            name="minio-1",
            service="minio",
            state="running",
            health="unhealthy",
            ports=(),
        ),
    )

    with patch(
        "pakebo.cli.commands.status.get_platform_status",
        return_value=PlatformStatus(containers=containers),
    ):
        status_command()

    output = capsys.readouterr().out

    assert "Degraded" in output
    assert "require attention" in output
