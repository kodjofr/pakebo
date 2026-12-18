"""Tests for the PAKEBO up CLI command."""

from unittest.mock import patch

from typer.testing import CliRunner

from pakebo.main import app

runner = CliRunner()


def test_up_command_starts_platform() -> None:
    with patch("pakebo.cli.commands.up.start_platform") as mock_start:
        result = runner.invoke(app, ["up"])

    assert result.exit_code == 0
    assert "Starting PAKEBO platform" in result.output
    assert "started successfully" in result.output
    mock_start.assert_called_once_with()


def test_up_command_handles_execution_error() -> None:
    from pakebo.deployment.compose_runner import ComposeExecutionError

    with patch(
        "pakebo.cli.commands.up.start_platform",
        side_effect=ComposeExecutionError("Docker is unavailable."),
    ):
        result = runner.invoke(app, ["up"])

    assert result.exit_code == 1
    assert "Unable to start PAKEBO platform" in result.output
    assert "Docker is unavailable" in result.output


def test_up_command_uses_current_project_directory() -> None:
    with patch("pakebo.cli.commands.up.start_platform") as mock_start:
        result = runner.invoke(app, ["up"])

    assert result.exit_code == 0
    mock_start.assert_called_once_with()
