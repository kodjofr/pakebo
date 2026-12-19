"""Tests for PAKEBO platform lifecycle management."""

from pathlib import Path
from unittest.mock import patch

import pytest

from pakebo.core.platform_manager import (
    PlatformStatus,
    get_platform_status,
    start_platform,
    stop_platform,
)
from pakebo.deployment.compose_runner import (
    ComposeExecutionError,
    ContainerStatus,
)


def test_start_platform_delegates_to_compose_runner(
    tmp_path: Path,
) -> None:
    with patch("pakebo.core.platform_manager.start_compose") as mock_start:
        start_platform(tmp_path)

    mock_start.assert_called_once_with(tmp_path)


def test_stop_platform_delegates_to_compose_runner(
    tmp_path: Path,
) -> None:
    with patch("pakebo.core.platform_manager.stop_compose") as mock_stop:
        stop_platform(tmp_path)

    mock_stop.assert_called_once_with(tmp_path)


def test_start_platform_propagates_compose_execution_error(
    tmp_path: Path,
) -> None:
    with (
        patch(
            "pakebo.core.platform_manager.start_compose",
            side_effect=ComposeExecutionError("Docker is unavailable."),
        ),
        pytest.raises(
            ComposeExecutionError,
            match="Docker is unavailable",
        ),
    ):
        start_platform(tmp_path)


def test_stop_platform_propagates_compose_execution_error(
    tmp_path: Path,
) -> None:
    with (
        patch(
            "pakebo.core.platform_manager.stop_compose",
            side_effect=ComposeExecutionError("Unable to stop platform."),
        ),
        pytest.raises(
            ComposeExecutionError,
            match="Unable to stop platform",
        ),
    ):
        stop_platform(tmp_path)


def make_container(
    name: str,
    state: str,
) -> ContainerStatus:
    return ContainerStatus(
        id=f"id-{name}",
        name=name,
        service=name,
        state=state,
        health=None,
        ports=(),
    )


def test_platform_status_is_running() -> None:
    status = PlatformStatus(
        containers=(
            make_container("minio", "running"),
            make_container("postgres", "running"),
        )
    )

    assert status.state == "running"


def test_platform_status_is_partial() -> None:
    status = PlatformStatus(
        containers=(
            make_container("minio", "running"),
            make_container("postgres", "exited"),
        )
    )

    assert status.state == "partial"


def test_platform_status_is_stopped() -> None:
    status = PlatformStatus(
        containers=(
            make_container("minio", "exited"),
            make_container("postgres", "created"),
        )
    )

    assert status.state == "stopped"


def test_platform_status_is_not_started() -> None:
    status = PlatformStatus(containers=())

    assert status.state == "not_started"


def test_get_platform_status_delegates_to_compose_runner(
    tmp_path: Path,
) -> None:
    containers = (make_container("minio", "running"),)

    with patch(
        "pakebo.core.platform_manager.get_compose_containers",
        return_value=containers,
    ) as mock_get:
        status = get_platform_status(tmp_path)

    mock_get.assert_called_once_with(tmp_path)
    assert status.containers == containers
    assert status.state == "running"


@pytest.mark.parametrize(
    "container_state",
    ["restarting", "paused", "dead", "unknown"],
)
def test_platform_status_is_degraded_for_abnormal_container_states(
    container_state: str,
) -> None:
    status = PlatformStatus(
        containers=(
            make_container("minio", "running"),
            make_container("postgres", container_state),
        )
    )

    assert status.state == "degraded"


def test_platform_status_is_degraded_for_unhealthy_container() -> None:
    container = ContainerStatus(
        id="id-minio",
        name="minio",
        service="minio",
        state="running",
        health="unhealthy",
        ports=(),
    )

    status = PlatformStatus(containers=(container,))

    assert status.state == "degraded"


def test_platform_status_is_running_when_health_is_not_reported() -> None:
    status = PlatformStatus(containers=(make_container("minio", "running"),))

    assert status.state == "running"
