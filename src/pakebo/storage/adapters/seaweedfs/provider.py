"""Provider for SeaweedFS object storage."""

from typing import Any

from pydantic import ValidationError

from pakebo.storage.adapters.seaweedfs.models import SeaweedFSStorageSettings
from pakebo.storage.models import (
    StorageCapability,
    StorageProtocol,
    StorageProviderMetadata,
    StorageType,
)
from pakebo.storage.providers.base import ObjectStorageProvider


class SeaweedFSProvider(ObjectStorageProvider):
    """Provider for SeaweedFS S3-compatible object storage."""

    @property
    def metadata(self) -> StorageProviderMetadata:
        """Return the SeaweedFS provider metadata."""
        return StorageProviderMetadata(
            name="seaweedfs",
            display_name="SeaweedFS",
            description=(
                "S3-compatible object storage provider powered by SeaweedFS."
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
        """Validate SeaweedFS connection settings.

        Raises:
            ValueError: If the supplied settings are invalid.
        """
        try:
            SeaweedFSStorageSettings.model_validate(settings)
        except ValidationError as exc:
            raise ValueError(
                f"Invalid SeaweedFS storage settings: {exc}"
            ) from exc
