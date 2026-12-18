"""Tests for Docker Compose generation from a PAKEBO profile."""

from pathlib import Path

import pytest
import yaml

from pakebo.core.project_initializer import initialize_project
from pakebo.deployment.compose import ComposeGenerationError, generate_compose
from pakebo.profiles.starter import build_starter_modules


def test_generate_compose_renders_starter_storage() -> None:
    rendered = generate_compose("finance-platform", build_starter_modules())
    document = yaml.safe_load(rendered)

    assert document["name"] == "finance-platform"
    assert list(document["services"]) == ["minio"]
    assert document["services"]["minio"]["image"] == (
        "minio/minio:RELEASE.2025-04-22T22-12-26Z"
    )
    assert document["services"]["minio"]["ports"] == ["9000:9000", "9001:9001"]
    assert document["volumes"] == {"minio-data": {}}
    assert "ingestion" not in rendered
    assert "airflow" not in rendered


def test_generate_compose_ignores_disabled_modules() -> None:
    modules = build_starter_modules()
    modules["storage"] = {
        "enabled": False,
        "provider": "minio",
        "settings": {},
    }

    with pytest.raises(ComposeGenerationError, match="No enabled module"):
        generate_compose("finance-platform", modules)


def test_generate_compose_rejects_unknown_provider() -> None:
    modules = {
        "storage": {
            "enabled": True,
            "provider": "s3",
            "settings": {},
        }
    }

    with pytest.raises(ComposeGenerationError, match="Provider 's3'"):
        generate_compose("finance-platform", modules)


def test_generate_compose_rejects_enabled_module_without_provider() -> None:
    modules = {
        "storage": {
            "enabled": True,
            "provider": None,
            "settings": {},
        }
    }

    with pytest.raises(ComposeGenerationError, match="without a valid provider"):
        generate_compose("finance-platform", modules)


def test_initialize_project_writes_starter_compose(tmp_path: Path) -> None:
    project_directory = initialize_project(
        project_name="finance-platform",
        destination=tmp_path,
        profile="starter",
    )

    document = yaml.safe_load(
        (project_directory / "docker-compose.yml").read_text(encoding="utf-8")
    )
    readme = (project_directory / "README.md").read_text(encoding="utf-8")

    assert document["services"]["minio"]["image"] == (
        "minio/minio:RELEASE.2025-04-22T22-12-26Z"
    )
    assert "docker compose up" in readme
