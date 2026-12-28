"""Factory for creating S3-compatible clients."""

from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from pakebo.storage.adapters.s3.exceptions import S3ConfigurationError
from pakebo.storage.adapters.s3.models import S3StorageSettings


class S3ClientFactory:
    """Create boto3 clients from PAKEBO S3 settings."""

    @staticmethod
    def create(settings: S3StorageSettings) -> Any:
        """Create a configured S3 client.

        Args:
            settings: Validated S3 connection settings.

        Returns:
            A configured boto3 S3 client.

        Raises:
            S3ConfigurationError: If the client cannot be created.
        """
        client_kwargs: dict[str, Any] = {
            "service_name": "s3",
            "region_name": settings.region,
            "verify": settings.verify_tls,
            "config": Config(
                s3={"addressing_style": settings.addressing_style.value},
            ),
        }

        if settings.endpoint_url is not None:
            client_kwargs["endpoint_url"] = settings.endpoint_url

        if settings.access_key_id is not None:
            secret_access_key = settings.secret_access_key

            if secret_access_key is None:
                raise S3ConfigurationError(
                    "Secret access key is required when an access key ID is provided."
                )

            client_kwargs["aws_access_key_id"] = (
                settings.access_key_id.get_secret_value()
            )
            client_kwargs["aws_secret_access_key"] = (
                secret_access_key.get_secret_value()
            )

        try:
            return boto3.client(**client_kwargs)
        except (BotoCoreError, ClientError, ValueError) as exc:
            raise S3ConfigurationError("Unable to create the S3 client.") from exc
