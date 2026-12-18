"""Tests for PAKEBO platform lifecycle management."""

from pathlib import Path
from unittest.mock import patch

import pytest

from pakebo.core.platform_manager import start_platform, stop_platform
from pakebo.deployment.compose_runner import ComposeExecutionError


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
