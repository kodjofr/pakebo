"""Registry for storage providers."""

from pakebo.storage.models import StorageType
from pakebo.storage.providers.base import ObjectStorageProvider


class StorageProviderError(ValueError):
    """Base exception for storage provider registry errors."""


class DuplicateStorageProviderError(StorageProviderError):
    """Raised when a provider is already registered."""


class StorageProviderNotFoundError(StorageProviderError):
    """Raised when a provider cannot be found."""


class InvalidStorageProviderError(StorageProviderError):
    """Raised when a provider does not satisfy the registry contract."""


class StorageProviderRegistry:
    """Registry of available object storage providers."""

    def __init__(self) -> None:
        self._providers: dict[str, ObjectStorageProvider] = {}

    def register(self, provider: ObjectStorageProvider) -> None:
        """Register an object storage provider."""
        metadata = provider.metadata

        if metadata.storage_type != StorageType.OBJECT:
            raise InvalidStorageProviderError(
                f"Provider '{metadata.name}' must have storage type "
                f"'{StorageType.OBJECT.value}'."
            )

        if metadata.name in self._providers:
            raise DuplicateStorageProviderError(
                f"Storage provider '{metadata.name}' is already registered."
            )

        self._providers[metadata.name] = provider

    def get(self, name: str) -> ObjectStorageProvider:
        """Retrieve a registered provider."""
        try:
            return self._providers[name]
        except KeyError as exc:
            raise StorageProviderNotFoundError(
                f"Storage provider '{name}' is not registered."
            ) from exc

    def list(self) -> list[ObjectStorageProvider]:
        """Return all registered providers."""
        return list(self._providers.values())

    def exists(self, name: str) -> bool:
        """Check whether a provider is registered."""
        return name in self._providers
