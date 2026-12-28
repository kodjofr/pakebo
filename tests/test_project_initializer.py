"""Tests for PAKEBO project initialization."""

from pathlib import Path

import pytest

from pakebo.config.loader import load_yaml_config
from pakebo.config.validator import ConfigValidationError, validate_config
from pakebo.core.project_initializer import (
    MODULE_ORDER,
    initialize_project,
)


@pytest.mark.parametrize(
    "profile",
    ["starter", "data-platform", "lakehouse", "custom"],
)
def test_initialize_project_creates_expected_files(
    tmp_path: Path,
    profile: str,
) -> None:
    project_directory = initialize_project(
        project_name="finance-platform",
        destination=tmp_path,
        profile=profile,  # type: ignore[arg-type]
    )

    assert project_directory == tmp_path / "finance-platform"
    assert project_directory.is_dir()

    assert (project_directory / "pakebo.yaml").is_file()
    assert (project_directory / "docker-compose.yml").is_file()
    assert (project_directory / "README.md").is_file()
    assert (project_directory / ".gitignore").is_file()


def test_initialize_project_generates_valid_configuration(
    tmp_path: Path,
) -> None:
    project_directory = initialize_project(
        project_name="finance-platform",
        destination=tmp_path,
        description="Finance data platform",
    )

    config_data = load_yaml_config(project_directory / "pakebo.yaml")
    config = validate_config(config_data)

    assert config.project.name == "finance-platform"
    assert config.project.version == "0.1.0"
    assert config.project.description == "Finance data platform"
    assert config.environment == "development"
    assert config.profile == "starter"
    assert config.deployment.provider == "docker-compose"
    assert config.deployment.project_name == "finance-platform"


def test_initialize_project_generates_all_initial_modules(
    tmp_path: Path,
) -> None:
    project_directory = initialize_project(
        project_name="finance-platform",
        destination=tmp_path,
    )

    config_data = load_yaml_config(project_directory / "pakebo.yaml")
    modules = config_data["modules"]

    assert list(modules) == list(MODULE_ORDER)
    assert set(modules) == set(MODULE_ORDER)


def test_initialize_project_enables_only_storage(
    tmp_path: Path,
) -> None:
    project_directory = initialize_project(
        project_name="finance-platform",
        destination=tmp_path,
    )

    config_data = load_yaml_config(project_directory / "pakebo.yaml")
    modules = config_data["modules"]

    assert modules["storage"]["enabled"] is True
    assert modules["storage"]["provider"] == "seaweedfs"

    for module_name, module_config in modules.items():
        if module_name == "storage":
            continue

        assert module_config["enabled"] is False
        assert module_config["provider"] is None


def test_initialize_project_rejects_existing_directory(
    tmp_path: Path,
) -> None:
    project_directory = tmp_path / "finance-platform"
    project_directory.mkdir()
    existing_file = project_directory / "existing.txt"
    existing_file.write_text("preserve this file", encoding="utf-8")

    with pytest.raises(FileExistsError):
        initialize_project(
            project_name="finance-platform",
            destination=tmp_path,
        )

    assert existing_file.read_text(encoding="utf-8") == "preserve this file"


def test_initialize_project_rejects_invalid_project_name(
    tmp_path: Path,
) -> None:
    with pytest.raises(ConfigValidationError):
        initialize_project(
            project_name="Finance Platform",
            destination=tmp_path,
        )

    assert not (tmp_path / "Finance Platform").exists()


def test_initialize_project_supports_missing_description(
    tmp_path: Path,
) -> None:
    project_directory = initialize_project(
        project_name="finance-platform",
        destination=tmp_path,
    )

    config_data = load_yaml_config(project_directory / "pakebo.yaml")

    assert "description" not in config_data["project"]


def test_initialize_project_writes_readme_and_gitignore(
    tmp_path: Path,
) -> None:
    project_directory = initialize_project(
        project_name="finance-platform",
        destination=tmp_path,
    )

    readme = (project_directory / "README.md").read_text(encoding="utf-8")
    gitignore = (project_directory / ".gitignore").read_text(encoding="utf-8")

    assert "# finance-platform" in readme
    assert "pakebo validate pakebo.yaml" in readme
    assert ".venv/" in gitignore
    assert ".env" in gitignore


def test_initialize_project_creates_missing_destination(
    tmp_path: Path,
) -> None:
    destination = tmp_path / "nested" / "projects"

    project_directory = initialize_project(
        project_name="finance-platform",
        destination=destination,
    )

    assert destination.is_dir()
    assert project_directory.is_dir()
    assert (project_directory / "pakebo.yaml").is_file()


def test_initialize_project_writes_storage_environment_variables(
    tmp_path: Path,
) -> None:
    project_directory = initialize_project(
        project_name="finance-platform",
        destination=tmp_path,
    )

    env_example = (
        project_directory / ".env.example"
    ).read_text(encoding="utf-8")

    assert "SEAWEEDFS_ACCESS_KEY_ID=admin" in env_example
    assert "SEAWEEDFS_SECRET_ACCESS_KEY=change-this-secret" in env_example
    assert "MINIO_ROOT_USER=pakebo" in env_example
    assert "MINIO_ROOT_PASSWORD=change-this-password" in env_example
