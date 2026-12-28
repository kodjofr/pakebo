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
    assert list(document["services"]) == ["seaweedfs"]

    service = document["services"]["seaweedfs"]

    assert service["image"] == "chrislusf/seaweedfs:4.59"
    assert service["command"] == ["mini", "-dir=/data"]
    assert service["ports"] == ["8333:8333"]
    assert service["volumes"] == ["seaweedfs-data:/data"]
    assert document["volumes"] == {"seaweedfs-data": {}}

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
    modules: dict[str, dict[str, object]] = {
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

    assert document["services"]["seaweedfs"]["image"] == (
        "chrislusf/seaweedfs:4.59"
    )
    assert "docker compose up" in readme


def test_generate_compose_renders_seaweedfs_storage() -> None:
    modules = {
        "storage": {
            "enabled": True,
            "provider": "seaweedfs",
            "settings": {},
        }
    }

    rendered = generate_compose("finance-platform", modules)
    document = yaml.safe_load(rendered)

    service = document["services"]["seaweedfs"]

    assert document["name"] == "finance-platform"
    assert service["image"] == "chrislusf/seaweedfs:4.59"
    assert service["command"] == ["mini", "-dir=/data"]
    assert service["ports"] == ["8333:8333"]
    assert service["volumes"] == ["seaweedfs-data:/data"]
    assert service["environment"]["AWS_ACCESS_KEY_ID"] == (
        "${SEAWEEDFS_ACCESS_KEY_ID:?Set SEAWEEDFS_ACCESS_KEY_ID in .env}"
    )
    assert service["environment"]["AWS_SECRET_ACCESS_KEY"] == (
        "${SEAWEEDFS_SECRET_ACCESS_KEY:?Set SEAWEEDFS_SECRET_ACCESS_KEY in .env}"
    )
    assert document["volumes"] == {"seaweedfs-data": {}}


def test_generate_compose_rejects_latest_seaweedfs_image() -> None:
    modules = {
        "storage": {
            "enabled": True,
            "provider": "seaweedfs",
            "settings": {"image": "chrislusf/seaweedfs:latest"},
        }
    }

    with pytest.raises(ComposeGenerationError, match="explicit version"):
        generate_compose("finance-platform", modules)


def test_generate_compose_rejects_invalid_seaweedfs_image() -> None:
    modules = {
        "storage": {
            "enabled": True,
            "provider": "seaweedfs",
            "settings": {"image": ""},
        }
    }

    with pytest.raises(ComposeGenerationError, match="non-empty string"):
        generate_compose("finance-platform", modules)


def test_generate_compose_preserves_minio_support() -> None:
    modules = {
        "storage": {
            "enabled": True,
            "provider": "minio",
            "settings": {},
        }
    }

    rendered = generate_compose("finance-platform", modules)
    document = yaml.safe_load(rendered)

    service = document["services"]["minio"]

    assert service["image"] == (
        "minio/minio:RELEASE.2025-04-22T22-12-26Z"
    )
    assert service["ports"] == ["9000:9000", "9001:9001"]
    assert document["volumes"] == {"minio-data": {}}