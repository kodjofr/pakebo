"""Tests for the PAKEBO init CLI command."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from pakebo.config.loader import load_yaml_config
from pakebo.main import app

runner = CliRunner()


def test_init_command_creates_project(tmp_path: Path) -> None:
    result = runner.invoke(
        app,
        [
            "init",
            "finance-platform",
            "--path",
            str(tmp_path),
            "--description",
            "Finance data platform",
        ],
    )

    project_directory = tmp_path / "finance-platform"

    assert result.exit_code == 0
    assert "initialized successfully" in result.output
    assert project_directory.is_dir()
    assert (project_directory / "pakebo.yaml").is_file()
    assert (project_directory / "docker-compose.yml").is_file()
    assert (project_directory / "README.md").is_file()
    assert (project_directory / ".gitignore").is_file()
    assert "Generated files:" in result.output
    assert "pakebo.yaml" in result.output
    assert "docker-compose.yml" in result.output
    assert ".env.example" in result.output
    assert "README.md" in result.output
    assert ".gitignore" in result.output
    assert "copy .env.example to .env" in result.output

    assert (project_directory / ".env.example").is_file()

    config = load_yaml_config(project_directory / "pakebo.yaml")

    assert config["project"]["name"] == "finance-platform"
    assert config["project"]["description"] == "Finance data platform"
    assert config["profile"] == "starter"


@pytest.mark.parametrize(
    "profile",
    ["starter", "data-platform", "lakehouse", "custom"],
)
def test_init_command_supports_all_profiles(
    tmp_path: Path,
    profile: str,
) -> None:
    result = runner.invoke(
        app,
        [
            "init",
            "finance-platform",
            "--path",
            str(tmp_path),
            "--profile",
            profile,
        ],
    )

    assert result.exit_code == 0

    config = load_yaml_config(tmp_path / "finance-platform" / "pakebo.yaml")

    assert config["profile"] == profile


def test_init_command_rejects_existing_project(
    tmp_path: Path,
) -> None:
    project_directory = tmp_path / "finance-platform"
    project_directory.mkdir()

    existing_file = project_directory / "existing.txt"
    existing_file.write_text("preserve this file", encoding="utf-8")

    result = runner.invoke(
        app,
        [
            "init",
            "finance-platform",
            "--path",
            str(tmp_path),
        ],
    )

    assert result.exit_code == 1
    assert "already exists" in result.output
    assert existing_file.read_text(encoding="utf-8") == "preserve this file"


def test_init_command_rejects_invalid_project_name(
    tmp_path: Path,
) -> None:
    result = runner.invoke(
        app,
        [
            "init",
            "Finance Platform",
            "--path",
            str(tmp_path),
        ],
    )

    assert result.exit_code == 1
    assert "Invalid project configuration" in result.output
    assert not (tmp_path / "Finance Platform").exists()


def test_init_command_rejects_unsupported_profile(
    tmp_path: Path,
) -> None:
    result = runner.invoke(
        app,
        [
            "init",
            "finance-platform",
            "--path",
            str(tmp_path),
            "--profile",
            "enterprise",
        ],
    )

    assert result.exit_code != 0
    assert not (tmp_path / "finance-platform").exists()
