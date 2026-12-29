"""Tests for the S3 client factory."""

from unittest.mock import MagicMock

import boto3
import pytest
from botocore.config import Config
from pydantic import SecretStr

from pakebo.storage.adapters.s3.exceptions import S3ConfigurationError
from pakebo.storage.adapters.s3.factory import S3ClientFactory
from pakebo.storage.adapters.s3.models import (
    S3AddressingStyle,
    S3StorageSettings,
)
from pakebo.storage.adapters.seaweedfs import SeaweedFSStorageSettings


def test_factory_creates_s3_client(monkeypatch: pytest.MonkeyPatch) -> None:
    expected_client = MagicMock()
    mock_client = MagicMock(return_value=expected_client)
    monkeypatch.setattr(boto3, "client", mock_client)

    settings = S3StorageSettings()

    result = S3ClientFactory.create(settings)

    assert result is expected_client
    mock_client.assert_called_once()

    kwargs = mock_client.call_args.kwargs
    assert kwargs["service_name"] == "s3"
    assert kwargs["region_name"] == "us-east-1"
    assert kwargs["verify"] is True
    assert isinstance(kwargs["config"], Config)
    assert vars(kwargs["config"])["s3"]["addressing_style"] == "auto"
    assert "endpoint_url" not in kwargs


def test_factory_configures_custom_endpoint(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mock_client = MagicMock(return_value=MagicMock())
    monkeypatch.setattr(boto3, "client", mock_client)

    settings = S3StorageSettings(
        endpoint_url="http://localhost:8333",
        region="eu-west-1",
        bucket="data-lake",
        verify_tls=False,
        addressing_style=S3AddressingStyle.PATH,
    )

    S3ClientFactory.create(settings)

    kwargs = mock_client.call_args.kwargs

    assert kwargs["endpoint_url"] == "http://localhost:8333"
    assert kwargs["region_name"] == "eu-west-1"
    assert kwargs["verify"] is False
    assert kwargs["config"].s3["addressing_style"] == "path"


def test_factory_passes_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mock_client = MagicMock(return_value=MagicMock())
    monkeypatch.setattr(boto3, "client", mock_client)

    settings = S3StorageSettings(
        access_key_id=SecretStr("test-access-key"),
        secret_access_key=SecretStr("test-secret-key"),
    )

    S3ClientFactory.create(settings)

    kwargs = mock_client.call_args.kwargs

    assert kwargs["aws_access_key_id"] == "test-access-key"
    assert kwargs["aws_secret_access_key"] == "test-secret-key"


def test_factory_does_not_pass_missing_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mock_client = MagicMock(return_value=MagicMock())
    monkeypatch.setattr(boto3, "client", mock_client)

    S3ClientFactory.create(S3StorageSettings())

    kwargs = mock_client.call_args.kwargs

    assert "aws_access_key_id" not in kwargs
    assert "aws_secret_access_key" not in kwargs


def test_factory_wraps_configuration_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mock_client = MagicMock(side_effect=ValueError("invalid configuration"))
    monkeypatch.setattr(boto3, "client", mock_client)

    with pytest.raises(S3ConfigurationError) as exc_info:
        S3ClientFactory.create(S3StorageSettings())

    assert isinstance(exc_info.value.__cause__, ValueError)
    assert "Unable to create the S3 client" in str(exc_info.value)


def test_factory_creates_client_from_seaweedfs_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    expected_client = MagicMock()
    mock_client = MagicMock(return_value=expected_client)
    monkeypatch.setattr(boto3, "client", mock_client)

    settings = SeaweedFSStorageSettings(
        endpoint_url="http://localhost:8333",
        access_key_id=SecretStr("admin"),
        secret_access_key=SecretStr("admin"),
    )

    result = S3ClientFactory.create(settings)

    assert result is expected_client

    kwargs = mock_client.call_args.kwargs

    assert kwargs["service_name"] == "s3"
    assert kwargs["endpoint_url"] == "http://localhost:8333"
    assert kwargs["region_name"] == "us-east-1"
    assert kwargs["aws_access_key_id"] == "admin"
    assert kwargs["aws_secret_access_key"] == "admin"

    config = kwargs["config"]
    assert isinstance(config, Config)
    assert vars(config)["s3"] == {"addressing_style": "path"}
