"""PAKEBO environment diagnostic command."""

from pathlib import Path

import typer

from pakebo.cli.output import (
    print_error,
    print_info,
    print_success,
    print_table,
    print_warning,
)
from pakebo.core.doctor import DiagnosticCheck, run_diagnostics

PROJECT_DIRECTORY_ARGUMENT = typer.Argument(
    Path("."),
    help="The directory containing the PAKEBO project.",
)


def _format_check_status(status: str) -> str:
    """Format a diagnostic status for terminal output."""
    return {
        "pass": "[success]PASS[/]",
        "warn": "[warning]WARN[/]",
        "fail": "[error]FAIL[/]",
    }[status]


def _format_check_row(check: DiagnosticCheck) -> tuple[str, str, str]:
    """Build a table row for a diagnostic check."""
    return (
        _format_check_status(check.status),
        check.name,
        check.message,
    )


def doctor_command(
    project_directory: Path = PROJECT_DIRECTORY_ARGUMENT,
) -> None:
    """Diagnose the current PAKEBO project and execution environment."""
    print_info("Running PAKEBO diagnostics...")

    report = run_diagnostics(project_directory)

    rows = [_format_check_row(check) for check in report.checks]

    print_table(
        "PAKEBO Doctor",
        ["Status", "Check", "Details"],
        rows,
    )

    for check in report.checks:
        if check.recommendation:
            print_warning(f"{check.name}: {check.recommendation}")

    print_info(
        f"Summary: {report.passed_count} passed, "
        f"{report.warning_count} warnings, "
        f"{report.failed_count} failed"
    )

    if report.has_failures:
        print_error("PAKEBO diagnostics detected failures.")
        raise typer.Exit(code=1)

    print_success("PAKEBO diagnostics completed.")
