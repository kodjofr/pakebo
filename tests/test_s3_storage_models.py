"""Tests for S3-compatible storage configuration models."""

import pytest
from pydantic import SecretStr, ValidationError

from pakebo.storage.adapters.s3.models import (
    S3AddressingStyle,
    S3StorageSettings,
)


def test_s3_settings_default_values() -> None:
    settings = S3StorageSettings()

    assert settings.endpoint_url is None
    assert settings.region == "us-east-1"
    assert settings.bucket is None
    assert settings.access_key_id is None
    assert settings.secret_access_key is None
    assert settings.verify_tls is True
    assert settings.addressing_style == S3AddressingStyle.AUTO


def test_s3_settings_accepts_custom_endpoint() -> None:
    settings = S3StorageSettings(
        endpoint_url="http://localhost:8333",
        region="eu-west-1",
        bucket="data-lake",
        access_key_id=SecretStr("access-key"),
        secret_access_key=SecretStr("secret-key"),
        addressing_style=S3AddressingStyle.PATH,
    )

    assert settings.endpoint_url == "http://localhost:8333"
    assert settings.region == "eu-west-1"
    assert settings.bucket == "data-lake"
    assert settings.access_key_id is not None
    assert settings.secret_access_key is not None
    assert settings.addressing_style == S3AddressingStyle.PATH


@pytest.mark.parametrize(
    "endpoint",
    [
        "",
        "localhost:8333",
        "ftp://localhost:8333",
        "http://",
        "https://user:password@example.com",
        "http://localhost:8333?token=secret",
        "http://localhost:8333#fragment",
    ],
)
def test_s3_settings_rejects_invalid_endpoint(endpoint: str) -> None:
    with pytest.raises(ValidationError):
        S3StorageSettings(endpoint_url=endpoint)


def test_s3_settings_accepts_https_endpoint() -> None:
    settings = S3StorageSettings(
        endpoint_url="https://s3.example.com",
    )

    assert settings.endpoint_url == "https://s3.example.com"


def test_s3_settings_accepts_aws_without_endpoint() -> None:
    settings = S3StorageSettings(
        region="eu-west-1",
        bucket="production-data",
    )

    assert settings.endpoint_url is None
    assert settings.region == "eu-west-1"


def test_s3_settings_rejects_access_key_without_secret() -> None:
    with pytest.raises(ValidationError, match="provided together"):
        S3StorageSettings(
            access_key_id=SecretStr("access-key"),
        )


def test_s3_settings_rejects_secret_without_access_key() -> None:
    with pytest.raises(ValidationError, match="provided together"):
        S3StorageSettings(
            secret_access_key=SecretStr("secret-key"),
        )


@pytest.mark.parametrize(
    "field",
    ["access_key_id", "secret_access_key"],
)
def test_s3_settings_rejects_empty_credentials(field: str) -> None:
    settings = {
        "access_key_id": SecretStr("access-key"),
        "secret_access_key": SecretStr("secret-key"),
    }
    settings[field] = SecretStr(" ")

    with pytest.raises(ValidationError):
        S3StorageSettings(**settings)


@pytest.mark.parametrize(
    "style",
    [
        S3AddressingStyle.AUTO,
        S3AddressingStyle.PATH,
        S3AddressingStyle.VIRTUAL,
    ],
)
def test_s3_settings_accepts_addressing_styles(
    style: S3AddressingStyle,
) -> None:
    settings = S3StorageSettings(addressing_style=style)

    assert settings.addressing_style == style


def test_s3_settings_rejects_unknown_addressing_style() -> None:
    with pytest.raises(ValidationError):
        S3StorageSettings(addressing_style="invalid")  # type: ignore[arg-type]


def test_s3_settings_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        S3StorageSettings(unknown_setting="value")  # type: ignore[call-arg]


def test_s3_settings_strips_endpoint_whitespace() -> None:
    settings = S3StorageSettings(
        endpoint_url="  https://s3.example.com  ",
    )

    assert settings.endpoint_url == "https://s3.example.com"


def test_s3_settings_rejects_empty_region() -> None:
    with pytest.raises(ValidationError):
        S3StorageSettings(region="   ")


def test_s3_settings_rejects_empty_bucket() -> None:
    with pytest.raises(ValidationError):
        S3StorageSettings(bucket="   ")
