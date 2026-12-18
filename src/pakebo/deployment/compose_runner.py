"""Execute Docker Compose operations for PAKEBO projects."""

import subprocess
from pathlib import Path

COMPOSE_FILE = "docker-compose.yml"


class ComposeExecutionError(RuntimeError):
    """Raised when a Docker Compose operation fails."""


class ComposeFileNotFoundError(ComposeExecutionError):
    """Raised when the Docker Compose file does not exist."""


def _run_compose(
    project_directory: str | Path,
    operation: str,
) -> None:
    """Execute a Docker Compose operation in a project directory."""
    directory = Path(project_directory).expanduser().resolve()
    compose_file = directory / COMPOSE_FILE

    if not compose_file.is_file():
        raise ComposeFileNotFoundError(f"Docker Compose file not found: {compose_file}")

    command = ["docker", "compose", operation]

    if operation == "up":
        command.append("-d")

    try:
        subprocess.run(
            command,
            cwd=directory,
            check=True,
            capture_output=True,
            text=True,
        )

    except FileNotFoundError as exc:
        raise ComposeExecutionError(
            "Docker CLI was not found. Install Docker and ensure it is "
            "available in your PATH."
        ) from exc

    except subprocess.CalledProcessError as exc:
        details = (exc.stderr or exc.stdout or "").strip()

        message = f"Docker Compose '{operation}' failed."

        if details:
            message = f"{message} {details}"

        raise ComposeExecutionError(message) from exc

    except OSError as exc:
        raise ComposeExecutionError(f"Unable to execute Docker Compose: {exc}") from exc


def start_compose(project_directory: str | Path = ".") -> None:
    """Start project services in detached mode."""
    _run_compose(project_directory, "up")


def stop_compose(project_directory: str | Path = ".") -> None:
    """Stop and remove project containers without deleting volumes."""
    _run_compose(project_directory, "down")
