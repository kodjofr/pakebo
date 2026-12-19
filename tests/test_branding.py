"""Tests for PAKEBO CLI branding."""

from io import StringIO
from pathlib import Path

import pytest
from rich.console import Console

from pakebo.cli import branding
from pakebo.cli.console import PAKEBO_THEME


@pytest.fixture
def captured_console(monkeypatch: pytest.MonkeyPatch) -> StringIO:
    """Capture branding output."""
    stream = StringIO()
    test_console = Console(
        file=stream,
        theme=PAKEBO_THEME,
        force_terminal=False,
    )
    monkeypatch.setattr(branding, "console", test_console)
    return stream


def create_project(project_directory: Path) -> Path:
    """Create a minimal PAKEBO project."""
    project_directory.mkdir(parents=True)
    (project_directory / "pakebo.yaml").write_text(
        "project: test-project\n",
        encoding="utf-8",
    )
    return project_directory


def test_find_project_root(tmp_path: Path) -> None:
    project_directory = create_project(tmp_path / "project")
    nested_directory = project_directory / "src" / "pipelines"
    nested_directory.mkdir(parents=True)

    assert branding.find_project_root(nested_directory) == project_directory


def test_find_project_root_returns_none_outside_project(
    tmp_path: Path,
) -> None:
    assert branding.find_project_root(tmp_path) is None


def test_load_ascii_banner() -> None:
    banner = branding.load_ascii_banner()

    assert "██████╗" in banner
    assert "Build sovereign data platforms, anywhere." in banner


def test_show_first_run_banner(
    tmp_path: Path,
    captured_console: StringIO,
) -> None:
    project_directory = create_project(tmp_path / "project")

    displayed = branding.show_first_run_banner(project_directory)

    assert displayed is True
    assert "██████╗" in captured_console.getvalue()
    assert (project_directory / ".pakebo" / ".branding_shown").is_file()


def test_show_first_run_banner_only_once(
    tmp_path: Path,
    captured_console: StringIO,
) -> None:
    project_directory = create_project(tmp_path / "project")

    first_display = branding.show_first_run_banner(project_directory)
    first_output = captured_console.getvalue()

    second_display = branding.show_first_run_banner(project_directory)
    second_output = captured_console.getvalue()

    assert first_display is True
    assert second_display is False
    assert first_output == second_output


def test_show_first_run_banner_does_nothing_outside_project(
    tmp_path: Path,
    captured_console: StringIO,
) -> None:
    displayed = branding.show_first_run_banner(tmp_path)

    assert displayed is False
    assert captured_console.getvalue() == ""
    assert not (tmp_path / ".pakebo").exists()


def test_show_first_run_banner_handles_existing_marker(
    tmp_path: Path,
    captured_console: StringIO,
) -> None:
    project_directory = create_project(tmp_path / "project")
    state_directory = project_directory / ".pakebo"
    state_directory.mkdir()
    (state_directory / ".branding_shown").touch()

    displayed = branding.show_first_run_banner(project_directory)

    assert displayed is False
    assert captured_console.getvalue() == ""
