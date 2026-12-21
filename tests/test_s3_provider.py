"""Tests for the generic S3 storage provider."""

import pytest

from pakebo.storage.adapters.s3 import S3Provider
from pakebo.storage.models import (
    StorageCapability,
    StorageProtocol,
    StorageType,
)
from pakebo.storage.providers import StorageProviderRegistry


def test_s3_provider_metadata() -> None:
    provider = S3Provider()

    assert provider.metadata.name == "s3"
    assert provider.metadata.storage_type == StorageType.OBJECT
    assert StorageProtocol.S3 in provider.metadata.protocols
    assert (
        StorageCapability.ENCRYPTION_IN_TRANSIT
        in provider.metadata.capabilities
    )


def test_s3_provider_validates_minimal_settings() -> None:
    provider = S3Provider()

    provider.validate_settings({})


def test_s3_provider_validates_custom_s3_settings() -> None:
    provider = S3Provider()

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


def test_s3_provider_validates_aws_settings() -> None:
    provider = S3Provider()

    provider.validate_settings(
        {
            "region": "eu-west-1",
            "bucket": "production-data",
        }
    )


def test_s3_provider_rejects_incomplete_credentials() -> None:
    provider = S3Provider()

    with pytest.raises(ValueError, match="provided together"):
        provider.validate_settings(
            {
                "access_key_id": "access-key",
            }
        )


def test_s3_provider_rejects_invalid_endpoint() -> None:
    provider = S3Provider()

    with pytest.raises(ValueError, match="endpoint_url"):
        provider.validate_settings(
            {
                "endpoint_url": "ftp://invalid-endpoint",
            }
        )


def test_s3_provider_can_be_registered() -> None:
    registry = StorageProviderRegistry()
    provider = S3Provider()

    registry.register(provider)

    assert registry.exists("s3")
    assert registry.get("s3") is provider


def test_s3_provider_settings_do_not_expose_secret() -> None:
    from pakebo.storage.adapters.s3 import S3StorageSettings

    settings = S3StorageSettings(
        access_key_id="access-key",
        secret_access_key="super-secret-value",
    )

    assert "super-secret-value" not in str(settings)
    assert "**********" in str(settings)
