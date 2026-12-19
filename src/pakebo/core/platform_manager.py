"""Application services for managing PAKEBO platform lifecycle."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pakebo.deployment.compose_runner import (
    ContainerStatus,
    get_compose_containers,
    start_compose,
    stop_compose,
)

type PlatformState = Literal[
    "running",
    "partial",
    "stopped",
    "degraded",
    "not_started",
]

STOPPED_CONTAINER_STATES = frozenset({"exited", "created"})
DEGRADED_CONTAINER_STATES = frozenset({"restarting", "paused", "dead"})
KNOWN_CONTAINER_STATES = frozenset(
    {"running", *STOPPED_CONTAINER_STATES, *DEGRADED_CONTAINER_STATES}
)


@dataclass(frozen=True, slots=True)
class PlatformStatus:
    """Represent the overall status of a PAKEBO platform."""

    containers: tuple[ContainerStatus, ...]

    @property
    def state(self) -> PlatformState:
        """Calculate the overall platform state from its containers."""
        if not self.containers:
            return "not_started"

        if any(
            container.state not in KNOWN_CONTAINER_STATES
            or container.state in DEGRADED_CONTAINER_STATES
            or container.health == "unhealthy"
            for container in self.containers
        ):
            return "degraded"

        running_count = sum(
            container.state == "running" for container in self.containers
        )

        if running_count == len(self.containers):
            return "running"

        if running_count > 0:
            return "partial"

        return "stopped"


def start_platform(project_directory: str | Path = ".") -> None:
    """Start the PAKEBO platform in the specified project directory."""
    start_compose(project_directory)


def stop_platform(project_directory: str | Path = ".") -> None:
    """Stop the PAKEBO platform in the specified project directory."""
    stop_compose(project_directory)


def get_platform_status(
    project_directory: str | Path = ".",
) -> PlatformStatus:
    """Retrieve and calculate the status of the PAKEBO platform."""
    containers = get_compose_containers(project_directory)
    return PlatformStatus(containers=containers)
