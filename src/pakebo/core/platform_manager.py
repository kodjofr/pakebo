"""Application services for managing PAKEBO platform lifecycle."""

from pathlib import Path

from pakebo.deployment.compose_runner import start_compose, stop_compose


def start_platform(project_directory: str | Path = ".") -> None:
    """Start the PAKEBO platform in the specified project directory."""
    start_compose(project_directory)


def stop_platform(project_directory: str | Path = ".") -> None:
    """Stop the PAKEBO platform in the specified project directory."""
    stop_compose(project_directory)
