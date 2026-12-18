"""Tests for Docker Compose execution."""

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from pakebo.deployment.compose_runner import (
    ComposeExecutionError,
    ComposeFileNotFoundError,
    start_compose,
    stop_compose,
)


def test_start_compose_executes_docker_compose_up(tmp_path: Path) -> None:
    (tmp_path / "docker-compose.yml").write_text(
        "services: {}\n",
        encoding="utf-8",
    )

    with patch("pakebo.deployment.compose_runner.subprocess.run") as mock_run:
        start_compose(tmp_path)

    mock_run.assert_called_once_with(
        ["docker", "compose", "up", "-d"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )


def test_stop_compose_executes_docker_compose_down(tmp_path: Path) -> None:
    (tmp_path / "docker-compose.yml").write_text(
        "services: {}\n",
        encoding="utf-8",
    )

    with patch("pakebo.deployment.compose_runner.subprocess.run") as mock_run:
        stop_compose(tmp_path)

    mock_run.assert_called_once_with(
        ["docker", "compose", "down"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize(
    "operation",
    [start_compose, stop_compose],
)
def test_compose_rejects_missing_compose_file(
    tmp_path: Path,
    operation: object,
) -> None:
    with pytest.raises(
        ComposeFileNotFoundError,
        match="Docker Compose file not found",
    ):
        operation(tmp_path)  # type: ignore[operator]


def test_start_compose_reports_missing_docker_cli(tmp_path: Path) -> None:
    (tmp_path / "docker-compose.yml").write_text(
        "services: {}\n",
        encoding="utf-8",
    )

    with (
        patch(
            "pakebo.deployment.compose_runner.subprocess.run",
            side_effect=FileNotFoundError,
        ),
        pytest.raises(
            ComposeExecutionError,
            match="Docker CLI was not found",
        ),
    ):
        start_compose(tmp_path)


def test_start_compose_reports_docker_compose_failure(
    tmp_path: Path,
) -> None:
    (tmp_path / "docker-compose.yml").write_text(
        "services: {}\n",
        encoding="utf-8",
    )

    error = subprocess.CalledProcessError(
        returncode=1,
        cmd=["docker", "compose", "up", "-d"],
        stderr="Cannot connect to the Docker daemon.",
    )

    with (
        patch(
            "pakebo.deployment.compose_runner.subprocess.run",
            side_effect=error,
        ),
        pytest.raises(
            ComposeExecutionError,
            match="Cannot connect to the Docker daemon",
        ),
    ):
        start_compose(tmp_path)


def test_stop_compose_reports_failure_without_stderr(
    tmp_path: Path,
) -> None:
    (tmp_path / "docker-compose.yml").write_text(
        "services: {}\n",
        encoding="utf-8",
    )

    error = subprocess.CalledProcessError(
        returncode=1,
        cmd=["docker", "compose", "down"],
        output="Docker Compose failed.",
    )

    with (
        patch(
            "pakebo.deployment.compose_runner.subprocess.run",
            side_effect=error,
        ),
        pytest.raises(
            ComposeExecutionError,
            match="Docker Compose failed.",
        ),
    ):
        stop_compose(tmp_path)


def test_start_compose_reports_operating_system_error(
    tmp_path: Path,
) -> None:
    (tmp_path / "docker-compose.yml").write_text(
        "services: {}\n",
        encoding="utf-8",
    )

    with (
        patch(
            "pakebo.deployment.compose_runner.subprocess.run",
            side_effect=PermissionError("Permission denied"),
        ),
        pytest.raises(
            ComposeExecutionError,
            match="Unable to execute Docker Compose",
        ),
    ):
        start_compose(tmp_path)
