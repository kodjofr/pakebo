"""Base contract for storage providers."""

from abc import ABC, abstractmethod
from typing import Any

from pakebo.storage.models import StorageProviderMetadata


class ObjectStorageProvider(ABC):
    """Abstract contract for object storage providers."""

    @property
    @abstractmethod
    def metadata(self) -> StorageProviderMetadata:
        """Return the provider metadata."""

    @abstractmethod
    def validate_settings(self, settings: dict[str, Any]) -> None:
        """Validate provider-specific settings.

        Raises:
            ValueError: If the supplied settings are invalid.
        """
