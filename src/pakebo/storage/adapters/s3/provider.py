"""Generic provider for S3-compatible object storage."""

from typing import Any

from pydantic import ValidationError

from pakebo.storage.adapters.s3.models import S3StorageSettings
from pakebo.storage.models import (
    StorageCapability,
    StorageProtocol,
    StorageProviderMetadata,
    StorageType,
)
from pakebo.storage.providers.base import ObjectStorageProvider


class S3Provider(ObjectStorageProvider):
    """Generic provider for S3-compatible storage services."""

    @property
    def metadata(self) -> StorageProviderMetadata:
        """Return the generic S3 provider metadata."""
        return StorageProviderMetadata(
            name="s3",
            display_name="S3-compatible Object Storage",
            description=(
                "Generic provider for services implementing the S3 protocol."
            ),
            storage_type=StorageType.OBJECT,
            protocols=frozenset({StorageProtocol.S3}),
            capabilities=frozenset(
                {
                    StorageCapability.ENCRYPTION_IN_TRANSIT,
                }
            ),
        )

    def validate_settings(self, settings: dict[str, Any]) -> None:
        """Validate S3-compatible provider settings.

        Raises:
            ValueError: If the supplied settings are invalid.
        """
        try:
            S3StorageSettings.model_validate(settings)
        except ValidationError as exc:
            raise ValueError(
                f"Invalid S3 storage settings: {exc}"
            ) from exc
