"""Tests for the PAKEBO doctor CLI command."""

from unittest.mock import patch

from typer.testing import CliRunner

from pakebo.core.doctor import DiagnosticCheck, DiagnosticReport
from pakebo.main import app

runner = CliRunner()


def make_report(
    checks: tuple[DiagnosticCheck, ...],
) -> DiagnosticReport:
    """Build a diagnostic report for CLI tests."""
    return DiagnosticReport(checks=checks)


def test_doctor_command_displays_successful_diagnostics() -> None:
    report = make_report(
        (
            DiagnosticCheck(
                name="Project directory",
                status="pass",
                message="Project directory exists.",
            ),
            DiagnosticCheck(
                name="Configuration",
                status="pass",
                message="Configuration is valid.",
            ),
        )
    )

    with patch(
        "pakebo.cli.commands.doctor.run_diagnostics",
        return_value=report,
    ):
        result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 0
    assert "PAKEBO Doctor" in result.output
    assert "Project directory" in result.output
    assert "Configuration is valid." in result.output
    assert "2 passed" in result.output
    assert "0 failed" in result.output


def test_doctor_command_displays_warnings() -> None:
    report = make_report(
        (
            DiagnosticCheck(
                name="Docker CLI",
                status="warn",
                message="Docker CLI was not found.",
                recommendation="Install Docker.",
            ),
        )
    )

    with patch(
        "pakebo.cli.commands.doctor.run_diagnostics",
        return_value=report,
    ):
        result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 0
    assert "WARN" in result.output
    assert "Docker CLI was not found." in result.output
    assert "Install Docker." in result.output
    assert "1 warnings" in result.output


def test_doctor_command_returns_error_when_diagnostics_fail() -> None:
    report = make_report(
        (
            DiagnosticCheck(
                name="Configuration",
                status="fail",
                message="Configuration validation failed.",
                recommendation="Fix pakebo.yaml.",
            ),
        )
    )

    with patch(
        "pakebo.cli.commands.doctor.run_diagnostics",
        return_value=report,
    ):
        result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 1
    assert "FAIL" in result.output
    assert "Configuration validation failed." in result.output
    assert "Fix pakebo.yaml." in result.output
    assert "1 failed" in result.output
    assert "diagnostics detected failures" in result.output


def test_doctor_command_accepts_project_directory() -> None:
    report = make_report(
        (
            DiagnosticCheck(
                name="Project directory",
                status="pass",
                message="Project directory exists.",
            ),
        )
    )

    with patch(
        "pakebo.cli.commands.doctor.run_diagnostics",
        return_value=report,
    ) as mock_diagnostics:
        result = runner.invoke(app, ["doctor", "/tmp/my-platform"])

    assert result.exit_code == 0
    mock_diagnostics.assert_called_once()
    assert str(mock_diagnostics.call_args.args[0]) == "/tmp/my-platform"
