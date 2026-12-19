"""Tests for PAKEBO diagnostic models."""

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

import pakebo.core.doctor as doctor
from pakebo.core.doctor import DiagnosticCheck, DiagnosticReport, run_diagnostics
from pakebo.core.platform_manager import PlatformStatus
from pakebo.deployment.compose_runner import ComposeExecutionError, ContainerStatus


def test_empty_diagnostic_report_is_successful() -> None:
    report = DiagnosticReport(checks=())

    assert report.status == "pass"
    assert report.passed_count == 0
    assert report.warning_count == 0
    assert report.failed_count == 0
    assert report.has_failures is False


def test_diagnostic_report_counts_check_statuses() -> None:
    report = DiagnosticReport(
        checks=(
            DiagnosticCheck("Configuration", "pass", "Configuration is valid."),
            DiagnosticCheck("Docker", "warn", "Docker is unavailable."),
            DiagnosticCheck(
                "Dependencies",
                "fail",
                "Invalid module dependencies.",
            ),
        )
    )

    assert report.passed_count == 1
    assert report.warning_count == 1
    assert report.failed_count == 1
    assert report.has_failures is True


@pytest.mark.parametrize(
    ("statuses", "expected"),
    [
        (("pass", "pass"), "pass"),
        (("pass", "warn"), "warn"),
        (("warn", "warn"), "warn"),
        (("pass", "fail"), "fail"),
        (("warn", "fail"), "fail"),
        (("fail", "fail"), "fail"),
    ],
)
def test_diagnostic_report_calculates_overall_status(
    statuses: tuple[str, ...],
    expected: str,
) -> None:
    report = DiagnosticReport(
        checks=tuple(
            DiagnosticCheck(
                name=f"Check {index}",
                status=status,  # type: ignore[arg-type]
                message="Diagnostic message.",
            )
            for index, status in enumerate(statuses)
        )
    )

    assert report.status == expected


def test_diagnostic_check_is_immutable() -> None:
    check = DiagnosticCheck(
        name="Docker",
        status="pass",
        message="Docker is available.",
    )

    with pytest.raises(AttributeError):
        check.status = "fail"  # type: ignore[misc]


def test_diagnostic_check_supports_recommendations() -> None:
    check = DiagnosticCheck(
        name="Docker",
        status="warn",
        message="Docker is unavailable.",
        recommendation="Install Docker and ensure it is available in PATH.",
    )

    assert check.recommendation is not None
    assert "Install Docker" in check.recommendation


def get_check(report, name):
    """Return a diagnostic check by name."""
    return next(check for check in report.checks if check.name == name)


def test_run_diagnostics_passes_for_valid_project(tmp_path):
    """A valid PAKEBO project should pass project and configuration checks."""
    project_root = Path(__file__).resolve().parents[1]
    example_config = project_root / "examples" / "pakebo.yaml"

    (tmp_path / "pakebo.yaml").write_text(
        example_config.read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    report = run_diagnostics(tmp_path)

    assert get_check(report, "Project directory").status == "pass"
    assert get_check(report, "Configuration").status == "pass"


def test_run_diagnostics_fails_when_configuration_is_missing(tmp_path):
    """A project without pakebo.yaml should fail the configuration check."""
    report = run_diagnostics(tmp_path)

    assert get_check(report, "Project directory").status == "pass"
    assert get_check(report, "Configuration").status == "fail"


def test_run_diagnostics_fails_when_yaml_is_invalid(tmp_path):
    """Invalid YAML should fail the configuration check."""
    (tmp_path / "pakebo.yaml").write_text(
        "project:\n  name: [invalid yaml",
        encoding="utf-8",
    )

    report = run_diagnostics(tmp_path)

    assert get_check(report, "Project directory").status == "pass"
    assert get_check(report, "Configuration").status == "fail"


def test_docker_cli_warns_when_unavailable(tmp_path, monkeypatch):
    """Docker CLI absence should produce a warning."""
    monkeypatch.setattr(doctor.shutil, "which", lambda _: None)

    report = doctor.run_diagnostics(tmp_path)

    assert get_check(report, "Docker CLI").status == "warn"


def test_docker_compose_warns_when_docker_is_unavailable(tmp_path, monkeypatch):
    """Docker Compose cannot be checked without Docker CLI."""
    monkeypatch.setattr(doctor.shutil, "which", lambda _: None)

    report = doctor.run_diagnostics(tmp_path)

    assert get_check(report, "Docker Compose").status == "warn"


def test_docker_cli_passes_when_available(tmp_path, monkeypatch):
    """Docker CLI availability should pass its diagnostic check."""
    monkeypatch.setattr(
        doctor.shutil,
        "which",
        lambda _: "/usr/bin/docker",
    )
    monkeypatch.setattr(
        doctor.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args=args[0],
            returncode=0,
            stdout="Docker version 28.0.0",
            stderr="",
        ),
    )

    report = doctor.run_diagnostics(tmp_path)

    assert get_check(report, "Docker CLI").status == "pass"
    assert get_check(report, "Docker Compose").status == "pass"


def test_docker_compose_warns_when_command_fails(tmp_path, monkeypatch):
    """Docker Compose command failure should produce a warning."""
    monkeypatch.setattr(
        doctor.shutil,
        "which",
        lambda _: "/usr/bin/docker",
    )
    monkeypatch.setattr(
        doctor.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args=args[0],
            returncode=1,
            stdout="",
            stderr="Docker Compose is unavailable",
        ),
    )

    report = doctor.run_diagnostics(tmp_path)

    assert get_check(report, "Docker CLI").status == "pass"
    assert get_check(report, "Docker Compose").status == "warn"


def test_compose_file_warns_when_missing(tmp_path, monkeypatch):
    """Missing Docker Compose file should produce a warning."""
    monkeypatch.setattr(doctor.shutil, "which", lambda _: None)

    report = doctor.run_diagnostics(tmp_path)

    assert get_check(report, "Docker Compose file").status == "warn"


def make_container(
    name: str,
    state: str,
    health: str | None = None,
) -> ContainerStatus:
    """Build a container status for diagnostic tests."""
    return ContainerStatus(
        id=f"id-{name}",
        name=name,
        service=name,
        state=state,
        health=health,
        ports=(),
    )


@pytest.mark.parametrize(
    ("containers", "expected_status"),
    [
        (
            (make_container("minio", "running", "healthy"),),
            "pass",
        ),
        (
            (
                make_container("minio", "running"),
                make_container("postgres", "exited"),
            ),
            "warn",
        ),
        (
            (make_container("minio", "exited"),),
            "warn",
        ),
        ((), "pass"),
        (
            (make_container("minio", "running", "unhealthy"),),
            "fail",
        ),
        (
            (make_container("minio", "restarting"),),
            "fail",
        ),
    ],
)
def test_container_status_diagnostic(
    tmp_path,
    containers,
    expected_status,
):
    """Container diagnostic should reflect the platform state."""
    platform_status = PlatformStatus(containers=containers)

    with patch(
        "pakebo.core.doctor.get_platform_status",
        return_value=platform_status,
    ):
        check = doctor._check_container_status(tmp_path)

    assert check.name == "Container status"
    assert check.status == expected_status


def test_container_status_warns_when_compose_execution_fails(tmp_path):
    """Compose execution errors should produce a warning."""
    with patch(
        "pakebo.core.doctor.get_platform_status",
        side_effect=ComposeExecutionError("Docker daemon is unavailable."),
    ):
        check = doctor._check_container_status(tmp_path)

    assert check.name == "Container status"
    assert check.status == "warn"
    assert "Docker daemon is unavailable" in check.message
    assert check.recommendation is not None


def test_container_status_is_skipped_when_docker_is_unavailable(
    tmp_path,
    monkeypatch,
):
    """Container status should be skipped without Docker CLI."""
    monkeypatch.setattr(doctor.shutil, "which", lambda _: None)

    with patch("pakebo.core.doctor.get_platform_status") as mock_status:
        report = doctor.run_diagnostics(tmp_path)

    check = get_check(report, "Container status")

    assert check.status == "warn"
    assert "Skipped" in check.message
    mock_status.assert_not_called()


def test_container_status_is_skipped_when_compose_file_is_missing(
    tmp_path,
    monkeypatch,
):
    """Container status should be skipped without a Compose file."""
    monkeypatch.setattr(
        doctor.shutil,
        "which",
        lambda _: "/usr/bin/docker",
    )
    monkeypatch.setattr(
        doctor.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args=args[0],
            returncode=0,
            stdout="Docker Compose version v2.30.0",
            stderr="",
        ),
    )

    with patch("pakebo.core.doctor.get_platform_status") as mock_status:
        report = doctor.run_diagnostics(tmp_path)

    check = get_check(report, "Container status")

    assert check.status == "warn"
    assert "Skipped" in check.message
    mock_status.assert_not_called()
