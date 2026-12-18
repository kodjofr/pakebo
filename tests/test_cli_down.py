"""Tests for the PAKEBO down CLI command."""

from unittest.mock import patch

from typer.testing import CliRunner

from pakebo.deployment.compose_runner import ComposeExecutionError
from pakebo.main import app

runner = CliRunner()


def test_down_command_stops_platform() -> None:
    with patch("pakebo.cli.commands.down.stop_platform") as mock_stop:
        result = runner.invoke(app, ["down"])

    assert result.exit_code == 0
    assert "Stopping PAKEBO platform" in result.output
    assert "stopped successfully" in result.output
    mock_stop.assert_called_once_with()


def test_down_command_handles_execution_error() -> None:
    with patch(
        "pakebo.cli.commands.down.stop_platform",
        side_effect=ComposeExecutionError("Docker is unavailable."),
    ):
        result = runner.invoke(app, ["down"])

    assert result.exit_code == 1
    assert "Unable to stop PAKEBO platform" in result.output
    assert "Docker is unavailable" in result.output
