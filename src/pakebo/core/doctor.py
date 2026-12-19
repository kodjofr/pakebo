"""Core services and models for PAKEBO platform diagnostics."""

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pakebo.config import (
    ConfigFileNotFoundError,
    ConfigFormatError,
    ConfigLoadError,
    ConfigValidationError,
    load_and_validate_config,
)
from pakebo.core.platform_manager import get_platform_status
from pakebo.deployment.compose_runner import ComposeExecutionError

type DiagnosticStatus = Literal["pass", "warn", "fail"]

CONFIG_FILENAME = "pakebo.yaml"


@dataclass(frozen=True, slots=True)
class DiagnosticCheck:
    """Represent the result of a single diagnostic check."""

    name: str
    status: DiagnosticStatus
    message: str
    recommendation: str | None = None


@dataclass(frozen=True, slots=True)
class DiagnosticReport:
    """Represent the complete result of a PAKEBO diagnostic."""

    checks: tuple[DiagnosticCheck, ...]

    @property
    def status(self) -> DiagnosticStatus:
        """Calculate the overall diagnostic status."""
        if any(check.status == "fail" for check in self.checks):
            return "fail"

        if any(check.status == "warn" for check in self.checks):
            return "warn"

        return "pass"

    @property
    def passed_count(self) -> int:
        """Return the number of successful checks."""
        return sum(check.status == "pass" for check in self.checks)

    @property
    def warning_count(self) -> int:
        """Return the number of checks requiring attention."""
        return sum(check.status == "warn" for check in self.checks)

    @property
    def failed_count(self) -> int:
        """Return the number of failed checks."""
        return sum(check.status == "fail" for check in self.checks)

    @property
    def has_failures(self) -> bool:
        """Return whether at least one check failed."""
        return self.failed_count > 0


def _check_project_directory(project_directory: Path) -> DiagnosticCheck:
    """Check whether the project directory exists."""
    if not project_directory.exists():
        return DiagnosticCheck(
            name="Project directory",
            status="fail",
            message=f"Directory '{project_directory}' does not exist.",
            recommendation="Provide an existing PAKEBO project directory.",
        )

    if not project_directory.is_dir():
        return DiagnosticCheck(
            name="Project directory",
            status="fail",
            message=f"'{project_directory}' is not a directory.",
            recommendation="Provide a directory containing a PAKEBO project.",
        )

    return DiagnosticCheck(
        name="Project directory",
        status="pass",
        message=f"Project directory found: '{project_directory}'.",
    )


def _check_configuration(project_directory: Path) -> DiagnosticCheck:
    """Check whether the project configuration is valid."""
    config_path = project_directory / CONFIG_FILENAME

    try:
        load_and_validate_config(config_path)
    except ConfigFileNotFoundError:
        return DiagnosticCheck(
            name="Configuration",
            status="fail",
            message=f"Configuration file '{CONFIG_FILENAME}' was not found.",
            recommendation="Create a project configuration using `pakebo init`.",
        )
    except ConfigFormatError as exc:
        return DiagnosticCheck(
            name="Configuration",
            status="fail",
            message=f"Configuration YAML is invalid: {exc}",
            recommendation="Correct the YAML syntax in pakebo.yaml.",
        )
    except ConfigValidationError as exc:
        return DiagnosticCheck(
            name="Configuration",
            status="fail",
            message=str(exc),
            recommendation="Correct the configuration errors in pakebo.yaml.",
        )
    except ConfigLoadError as exc:
        return DiagnosticCheck(
            name="Configuration",
            status="fail",
            message=f"Configuration could not be loaded: {exc}",
            recommendation="Check the file permissions and accessibility.",
        )

    return DiagnosticCheck(
        name="Configuration",
        status="pass",
        message="Configuration loaded and validated successfully.",
    )


def _check_docker_cli() -> DiagnosticCheck:
    """Check whether the Docker CLI is installed."""
    docker_path = shutil.which("docker")

    if docker_path is None:
        return DiagnosticCheck(
            name="Docker CLI",
            status="warn",
            message="Docker CLI is not installed or is not available in PATH.",
            recommendation="Install Docker Engine or Docker Desktop.",
        )

    return DiagnosticCheck(
        name="Docker CLI",
        status="pass",
        message=f"Docker CLI found: '{docker_path}'.",
    )


def _check_docker_compose() -> DiagnosticCheck:
    """Check whether the Docker Compose plugin is available."""
    if shutil.which("docker") is None:
        return DiagnosticCheck(
            name="Docker Compose",
            status="warn",
            message=(
                "Docker Compose could not be checked because Docker CLI is unavailable."
            ),
            recommendation="Install Docker before checking Docker Compose.",
        )

    try:
        result = subprocess.run(
            ["docker", "compose", "version"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return DiagnosticCheck(
            name="Docker Compose",
            status="warn",
            message=f"Docker Compose check could not be completed: {exc}",
            recommendation="Verify your Docker installation.",
        )

    if result.returncode != 0:
        detail = result.stderr.strip() or "Docker Compose command failed."

        return DiagnosticCheck(
            name="Docker Compose",
            status="warn",
            message=detail,
            recommendation="Install or enable the Docker Compose plugin.",
        )

    return DiagnosticCheck(
        name="Docker Compose",
        status="pass",
        message=result.stdout.strip() or "Docker Compose is available.",
    )


def _check_compose_file(project_directory: Path) -> DiagnosticCheck:
    """Check whether the Docker Compose configuration file exists."""
    compose_path = project_directory / "docker-compose.yml"

    if not compose_path.is_file():
        return DiagnosticCheck(
            name="Docker Compose file",
            status="warn",
            message="Docker Compose file 'docker-compose.yml' was not found.",
            recommendation=(
                "Generate it with `pakebo init` or regenerate "
                "the project configuration."
            ),
        )

    return DiagnosticCheck(
        name="Docker Compose file",
        status="pass",
        message="Docker Compose configuration file found.",
    )


def _check_container_status(project_directory: Path) -> DiagnosticCheck:
    """Check the current state of PAKEBO platform containers."""
    try:
        platform_status = get_platform_status(project_directory)
    except ComposeExecutionError as exc:
        return DiagnosticCheck(
            name="Container status",
            status="warn",
            message=f"Container status could not be retrieved: {exc}",
            recommendation=(
                "Verify that Docker is running and Docker Compose is available."
            ),
        )

    state = platform_status.state

    if state == "running":
        return DiagnosticCheck(
            name="Container status",
            status="pass",
            message="All PAKEBO containers are running.",
        )

    if state == "not_started":
        return DiagnosticCheck(
            name="Container status",
            status="pass",
            message="No containers have been created yet.",
        )

    if state == "partial":
        return DiagnosticCheck(
            name="Container status",
            status="warn",
            message="Some PAKEBO containers are not running.",
            recommendation="Inspect stopped containers using `pakebo status`.",
        )

    if state == "stopped":
        return DiagnosticCheck(
            name="Container status",
            status="warn",
            message="All PAKEBO containers are stopped.",
            recommendation="Start the platform using `pakebo up` if required.",
        )

    return DiagnosticCheck(
        name="Container status",
        status="fail",
        message="The PAKEBO platform is degraded.",
        recommendation=(
            "Inspect container states and health checks using `pakebo status`."
        ),
    )


def run_diagnostics(
    project_directory: str | Path = ".",
) -> DiagnosticReport:
    """Run diagnostic checks against a PAKEBO project."""
    directory = Path(project_directory).expanduser().resolve()

    project_check = _check_project_directory(directory)

    if directory.is_dir():
        configuration_check = _check_configuration(directory)
    else:
        configuration_check = DiagnosticCheck(
            name="Configuration",
            status="fail",
            message=(
                "Configuration could not be checked because "
                "the project directory is invalid."
            ),
            recommendation="Provide an existing PAKEBO project directory.",
        )

    docker_cli_check = _check_docker_cli()
    docker_compose_check = _check_docker_compose()
    compose_file_check = _check_compose_file(directory)

    compose_prerequisites_available = (
        docker_cli_check.status == "pass"
        and docker_compose_check.status == "pass"
        and compose_file_check.status == "pass"
    )

    if compose_prerequisites_available:
        container_check = _check_container_status(directory)
    else:
        container_check = DiagnosticCheck(
            name="Container status",
            status="warn",
            message=(
                "Skipped: Docker CLI, Docker Compose, "
                "or the Compose file is unavailable."
            ),
            recommendation=(
                "Resolve the Docker Compose prerequisites "
                "before checking container status."
            ),
        )

    return DiagnosticReport(
        checks=(
            project_check,
            configuration_check,
            docker_cli_check,
            docker_compose_check,
            compose_file_check,
            container_check,
        )
    )
