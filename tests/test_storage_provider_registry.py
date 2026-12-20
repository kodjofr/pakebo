"""Tests for storage provider contracts and registry."""

from typing import Any

import pytest

from pakebo.storage.models import (
    StorageProtocol,
    StorageProviderMetadata,
    StorageType,
)
from pakebo.storage.providers import (
    DuplicateStorageProviderError,
    ObjectStorageProvider,
    StorageProviderNotFoundError,
    StorageProviderRegistry,
)


class FakeObjectStorageProvider(ObjectStorageProvider):
    """Test implementation of an object storage provider."""

    @property
    def metadata(self) -> StorageProviderMetadata:
        return StorageProviderMetadata(
            name="fake-storage",
            display_name="Fake Storage",
            storage_type=StorageType.OBJECT,
            protocols=frozenset({StorageProtocol.S3}),
        )

    def validate_settings(self, settings: dict[str, Any]) -> None:
        if not settings.get("endpoint"):
            raise ValueError("An endpoint is required.")


def test_object_storage_provider_contract() -> None:
    provider = FakeObjectStorageProvider()

    assert provider.metadata.name == "fake-storage"
    assert provider.metadata.storage_type == StorageType.OBJECT


def test_object_storage_provider_validates_settings() -> None:
    provider = FakeObjectStorageProvider()

    provider.validate_settings({"endpoint": "http://localhost:8333"})


def test_object_storage_provider_rejects_invalid_settings() -> None:
    provider = FakeObjectStorageProvider()

    with pytest.raises(ValueError, match="endpoint"):
        provider.validate_settings({})


def test_object_storage_provider_cannot_be_instantiated_directly() -> None:
    with pytest.raises(TypeError):
        ObjectStorageProvider()


def test_registry_registers_provider() -> None:
    registry = StorageProviderRegistry()
    provider = FakeObjectStorageProvider()

    registry.register(provider)

    assert registry.exists("fake-storage")
    assert registry.get("fake-storage") is provider


def test_registry_rejects_duplicate_provider() -> None:
    registry = StorageProviderRegistry()

    registry.register(FakeObjectStorageProvider())

    with pytest.raises(
        DuplicateStorageProviderError,
        match="already registered",
    ):
        registry.register(FakeObjectStorageProvider())


def test_registry_retrieves_registered_providers() -> None:
    registry = StorageProviderRegistry()
    provider = FakeObjectStorageProvider()

    registry.register(provider)

    assert registry.list() == [provider]


def test_registry_rejects_unknown_provider() -> None:
    registry = StorageProviderRegistry()

    with pytest.raises(
        StorageProviderNotFoundError,
        match="not registered",
    ):
        registry.get("unknown-storage")


def test_registry_rejects_non_object_storage_provider() -> None:
    class BlockStorageProvider(ObjectStorageProvider):
        @property
        def metadata(self) -> StorageProviderMetadata:
            return StorageProviderMetadata(
                name="block-storage",
                display_name="Block Storage",
                storage_type=StorageType.BLOCK,
            )

        def validate_settings(self, settings: dict[str, Any]) -> None:
            pass

    from pakebo.storage.providers import InvalidStorageProviderError

    registry = StorageProviderRegistry()

    with pytest.raises(InvalidStorageProviderError, match="object"):
        registry.register(BlockStorageProvider())
