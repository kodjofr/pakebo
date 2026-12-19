"""Execute Docker Compose operations for PAKEBO projects."""

import json
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

COMPOSE_FILE = "docker-compose.yml"


@dataclass(frozen=True, slots=True)
class ContainerStatus:
    """Represent the status of a Docker Compose container."""

    id: str
    name: str
    service: str
    state: str
    health: str | None
    ports: tuple[str, ...]


class ComposeExecutionError(RuntimeError):
    """Raised when a Docker Compose operation fails."""


class ComposeFileNotFoundError(ComposeExecutionError):
    """Raised when the Docker Compose file does not exist."""


def _execute_compose(
    project_directory: str | Path,
    arguments: list[str],
) -> str:
    """Execute a Docker Compose command and return its standard output."""
    directory = Path(project_directory).expanduser().resolve()
    compose_file = directory / COMPOSE_FILE

    if not compose_file.is_file():
        raise ComposeFileNotFoundError(f"Docker Compose file not found: {compose_file}")

    command = ["docker", "compose", *arguments]

    try:
        result = subprocess.run(
            command,
            cwd=directory,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout

    except FileNotFoundError as exc:
        raise ComposeExecutionError(
            "Docker CLI was not found. Install Docker and ensure it is "
            "available in your PATH."
        ) from exc

    except subprocess.CalledProcessError as exc:
        details = (exc.stderr or exc.stdout or "").strip()
        message = f"Docker Compose '{arguments[0]}' failed."

        if details:
            message = f"{message} {details}"

        raise ComposeExecutionError(message) from exc

    except OSError as exc:
        raise ComposeExecutionError(f"Unable to execute Docker Compose: {exc}") from exc


def _format_ports(publishers: object) -> tuple[str, ...]:
    """Convert Docker Compose published ports into readable strings."""
    if not isinstance(publishers, list):
        return ()

    ports: list[str] = []

    for publisher in publishers:
        if not isinstance(publisher, Mapping):
            continue

        url = publisher.get("URL", "")
        published = publisher.get("PublishedPort", "")
        target = publisher.get("TargetPort", "")
        protocol = publisher.get("Protocol", "tcp")

        port = f"{published}->{target}/{protocol}"

        if url:
            port = f"{url}:{port}"

        ports.append(port)

    return tuple(ports)


def _parse_container(data: Mapping[str, object]) -> ContainerStatus:
    """Convert a Docker Compose JSON object into a container status."""
    container_id = data.get("ID", "")
    name = data.get("Name", "")
    service = data.get("Service", "")
    state = data.get("State", "")
    health = data.get("Health")

    return ContainerStatus(
        id=str(container_id),
        name=str(name),
        service=str(service),
        state=str(state).lower(),
        health=str(health).lower() if health else None,
        ports=_format_ports(data.get("Publishers")),
    )


def _parse_compose_output(output: str) -> tuple[ContainerStatus, ...]:
    """Parse Docker Compose JSON or JSON Lines output."""
    if not output.strip():
        return ()

    try:
        payload = json.loads(output)
    except json.JSONDecodeError:
        try:
            payload = [json.loads(line) for line in output.splitlines() if line.strip()]
        except json.JSONDecodeError as exc:
            raise ComposeExecutionError(
                "Docker Compose returned invalid JSON output."
            ) from exc

    if isinstance(payload, Mapping):
        containers = [payload]
    elif isinstance(payload, list):
        containers = payload
    else:
        raise ComposeExecutionError(
            "Docker Compose returned an unexpected JSON structure."
        )

    if not all(isinstance(item, Mapping) for item in containers):
        raise ComposeExecutionError(
            "Docker Compose returned an invalid container entry."
        )

    return tuple(_parse_container(item) for item in containers)


def _run_compose(
    project_directory: str | Path,
    operation: str,
) -> None:
    """Execute a Docker Compose lifecycle operation."""
    command = [operation]

    if operation == "up":
        command.append("-d")

    _execute_compose(project_directory, command)


def start_compose(project_directory: str | Path = ".") -> None:
    """Start project services in detached mode."""
    _run_compose(project_directory, "up")


def stop_compose(project_directory: str | Path = ".") -> None:
    """Stop and remove project containers without deleting volumes."""
    _run_compose(project_directory, "down")


def get_compose_containers(
    project_directory: str | Path = ".",
) -> tuple[ContainerStatus, ...]:
    """Retrieve all existing project containers, including stopped ones."""
    output = _execute_compose(
        project_directory,
        ["ps", "--all", "--format", "json"],
    )

    return _parse_compose_output(output)
