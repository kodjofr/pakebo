"""Tests for the S3 storage client."""

from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError, EndpointConnectionError

from pakebo.storage.adapters.s3.client import S3StorageClient
from pakebo.storage.adapters.s3.exceptions import S3ConnectionError
from pakebo.storage.adapters.s3.models import S3StorageSettings


def test_check_connection_uses_configured_bucket() -> None:
    mock_client = MagicMock()
    settings = S3StorageSettings(bucket="data-lake")

    storage = S3StorageClient(mock_client, settings)

    storage.check_connection()

    mock_client.head_bucket.assert_called_once_with(Bucket="data-lake")
    mock_client.list_buckets.assert_not_called()


def test_check_connection_lists_buckets_without_bucket() -> None:
    mock_client = MagicMock()
    settings = S3StorageSettings()

    storage = S3StorageClient(mock_client, settings)

    storage.check_connection()

    mock_client.list_buckets.assert_called_once_with()
    mock_client.head_bucket.assert_not_called()


def test_check_connection_wraps_client_error() -> None:
    mock_client = MagicMock()
    mock_client.head_bucket.side_effect = ClientError(
        {
            "Error": {
                "Code": "403",
                "Message": "Access Denied",
            },
        },
        "HeadBucket",
    )

    settings = S3StorageSettings(bucket="restricted-bucket")
    storage = S3StorageClient(mock_client, settings)

    with pytest.raises(S3ConnectionError) as exc_info:
        storage.check_connection()

    assert isinstance(exc_info.value.__cause__, ClientError)


def test_check_connection_wraps_network_error() -> None:
    mock_client = MagicMock()
    mock_client.list_buckets.side_effect = EndpointConnectionError(
        endpoint_url="http://localhost:8333",
    )

    storage = S3StorageClient(mock_client, S3StorageSettings())

    with pytest.raises(S3ConnectionError) as exc_info:
        storage.check_connection()

    assert isinstance(exc_info.value.__cause__, EndpointConnectionError)


def test_check_connection_does_not_hide_unexpected_errors() -> None:
    mock_client = MagicMock()
    mock_client.list_buckets.side_effect = RuntimeError("unexpected failure")

    storage = S3StorageClient(mock_client, S3StorageSettings())

    with pytest.raises(RuntimeError, match="unexpected failure"):
        storage.check_connection()
