"""Tests for Docker Compose execution."""

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from pakebo.deployment.compose_runner import (
    ComposeExecutionError,
    ComposeFileNotFoundError,
    ContainerStatus,
    _parse_compose_output,
    get_compose_containers,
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


def test_parse_compose_output_returns_empty_tuple_for_empty_output() -> None:
    assert _parse_compose_output("") == ()
    assert _parse_compose_output("  \n") == ()


def test_parse_compose_output_parses_json_array() -> None:
    output = """
    [
        {
            "ID": "container-123",
            "Name": "pakebo-minio-1",
            "Service": "minio",
            "State": "running",
            "Health": "healthy",
            "Publishers": [
                {
                    "URL": "0.0.0.0",
                    "PublishedPort": 9000,
                    "TargetPort": 9000,
                    "Protocol": "tcp"
                }
            ]
        }
    ]
    """

    containers = _parse_compose_output(output)

    assert containers == (
        ContainerStatus(
            id="container-123",
            name="pakebo-minio-1",
            service="minio",
            state="running",
            health="healthy",
            ports=("0.0.0.0:9000->9000/tcp",),
        ),
    )


def test_parse_compose_output_parses_json_lines() -> None:
    output = (
        '{"ID":"container-1","Name":"minio-1",'
        '"Service":"minio","State":"running"}\n'
        '{"ID":"container-2","Name":"postgres-1",'
        '"Service":"postgres","State":"exited"}\n'
    )

    containers = _parse_compose_output(output)

    assert len(containers) == 2
    assert containers[0].name == "minio-1"
    assert containers[1].name == "postgres-1"
    assert containers[1].state == "exited"


def test_parse_compose_output_parses_single_json_object() -> None:
    output = '{"ID":"container-1","Name":"minio-1","Service":"minio","State":"running"}'

    containers = _parse_compose_output(output)

    assert len(containers) == 1
    assert containers[0].name == "minio-1"


def test_parse_compose_output_rejects_invalid_json() -> None:
    with pytest.raises(
        ComposeExecutionError,
        match="invalid JSON",
    ):
        _parse_compose_output("not-json")


@pytest.mark.parametrize(
    "output",
    ['"unexpected"', "42", "null", "true"],
)
def test_parse_compose_output_rejects_unexpected_json_structure(
    output: str,
) -> None:
    with pytest.raises(
        ComposeExecutionError,
        match="unexpected JSON structure",
    ):
        _parse_compose_output(output)


def test_parse_compose_output_rejects_invalid_container_entry() -> None:
    with pytest.raises(
        ComposeExecutionError,
        match="invalid container entry",
    ):
        _parse_compose_output('[{"ID":"container-1"}, null]')


def test_get_compose_containers_executes_docker_compose_ps(
    tmp_path: Path,
) -> None:
    (tmp_path / "docker-compose.yml").write_text(
        "services: {}\n",
        encoding="utf-8",
    )

    output = (
        '{"ID":"container-1","Name":"minio-1","Service":"minio","State":"running"}\n'
    )

    with patch(
        "pakebo.deployment.compose_runner.subprocess.run",
        return_value=subprocess.CompletedProcess(
            args=["docker", "compose", "ps"],
            returncode=0,
            stdout=output,
            stderr="",
        ),
    ) as mock_run:
        containers = get_compose_containers(tmp_path)

    mock_run.assert_called_once_with(
        ["docker", "compose", "ps", "--all", "--format", "json"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
        text=True,
    )

    assert len(containers) == 1
    assert containers[0].name == "minio-1"
    assert containers[0].state == "running"


def test_get_compose_containers_rejects_missing_compose_file(
    tmp_path: Path,
) -> None:
    with pytest.raises(
        ComposeFileNotFoundError,
        match="Docker Compose file not found",
    ):
        get_compose_containers(tmp_path)
