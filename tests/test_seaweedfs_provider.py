"""Tests for the SeaweedFS storage provider."""
import pytest
from pydantic import SecretStr

from pakebo.storage.adapters.s3 import S3AddressingStyle
from pakebo.storage.adapters.seaweedfs import (
    SeaweedFSProvider,
    SeaweedFSStorageSettings,
)
from pakebo.storage.models import (
    StorageCapability,
    StorageProtocol,
    StorageType,
)
from pakebo.storage.providers import StorageProviderRegistry


def test_seaweedfs_provider_metadata() -> None:
    provider = SeaweedFSProvider()

    assert provider.metadata.name == "seaweedfs"
    assert provider.metadata.display_name == "SeaweedFS"
    assert provider.metadata.storage_type == StorageType.OBJECT
    assert StorageProtocol.S3 in provider.metadata.protocols
    assert (
        StorageCapability.ENCRYPTION_IN_TRANSIT
        in provider.metadata.capabilities
    )


def test_seaweedfs_settings_have_expected_defaults() -> None:
    settings = SeaweedFSStorageSettings()

    assert settings.endpoint_url == "http://seaweedfs:8333"
    assert settings.addressing_style == S3AddressingStyle.PATH
    assert settings.region == "us-east-1"
    assert settings.verify_tls is True


def test_seaweedfs_provider_validates_minimal_settings() -> None:
    provider = SeaweedFSProvider()

    provider.validate_settings({})


def test_seaweedfs_provider_validates_custom_settings() -> None:
    provider = SeaweedFSProvider()

    provider.validate_settings(
        {
            "endpoint_url": "http://localhost:8333",
            "region": "us-east-1",
            "bucket": "data-lake",
            "access_key_id": "access-key",
            "secret_access_key": "secret-key",
            "verify_tls": False,
            "addressing_style": "path",
        }
    )


def test_seaweedfs_provider_rejects_incomplete_credentials() -> None:
    provider = SeaweedFSProvider()

    with pytest.raises(ValueError, match="provided together"):
        provider.validate_settings(
            {
                "access_key_id": "access-key",
            }
        )


def test_seaweedfs_provider_rejects_invalid_endpoint() -> None:
    provider = SeaweedFSProvider()

    with pytest.raises(ValueError, match="endpoint_url"):
        provider.validate_settings(
            {
                "endpoint_url": "ftp://invalid-endpoint",
            }
        )


def test_seaweedfs_provider_rejects_unknown_settings() -> None:
    provider = SeaweedFSProvider()

    with pytest.raises(ValueError, match="extra"):
        provider.validate_settings(
            {
                "unknown_setting": "unexpected-value",
            }
        )


def test_seaweedfs_provider_can_be_registered() -> None:
    registry = StorageProviderRegistry()
    provider = SeaweedFSProvider()

    registry.register(provider)

    assert registry.exists("seaweedfs")
    assert registry.get("seaweedfs") is provider


def test_seaweedfs_settings_do_not_expose_secret() -> None:
    settings = SeaweedFSStorageSettings(
        access_key_id=SecretStr("access-key"),
        secret_access_key=SecretStr("super-secret-value"),
    )

    assert "super-secret-value" not in str(settings)
    assert "**********" in str(settings)
