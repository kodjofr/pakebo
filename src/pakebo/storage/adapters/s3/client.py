"""Client wrapper for S3-compatible object storage."""

from typing import Any

from botocore.exceptions import BotoCoreError, ClientError

from pakebo.storage.adapters.s3.exceptions import S3ConnectionError
from pakebo.storage.adapters.s3.models import S3StorageSettings


class S3StorageClient:
    """Encapsulate connection checks for S3-compatible storage."""

    def __init__(
        self,
        client: Any,
        settings: S3StorageSettings,
    ) -> None:
        """Initialize the storage client.

        Args:
            client: Configured boto3 S3 client.
            settings: Validated S3 settings.
        """
        self._client = client
        self._settings = settings

    def check_connection(self) -> None:
        """Verify connectivity and access to the configured S3 service.

        If a bucket is configured, its accessibility is checked.
        Otherwise, the service bucket listing endpoint is queried.

        Raises:
            S3ConnectionError: If the service cannot be reached or accessed.
        """
        try:
            if self._settings.bucket is not None:
                self._client.head_bucket(Bucket=self._settings.bucket)
            else:
                self._client.list_buckets()
        except (BotoCoreError, ClientError) as exc:
            raise S3ConnectionError(
                "Unable to connect to the S3 storage service "
                "or verify the configured permissions."
            ) from exc
