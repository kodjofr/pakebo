"""Tests for storage models."""

import pytest
from pydantic import ValidationError

from pakebo.storage.models import (
    StorageCapability,
    StorageProtocol,
    StorageProviderMetadata,
    StorageType,
)


def test_storage_provider_metadata_creation() -> None:
    metadata = StorageProviderMetadata(
        name="seaweedfs",
        display_name="SeaweedFS",
        description="Distributed object storage.",
        storage_type=StorageType.OBJECT,
        protocols=frozenset({StorageProtocol.S3}),
        capabilities=frozenset(
            {
                StorageCapability.VERSIONING,
                StorageCapability.ERASURE_CODING,
            }
        ),
    )

    assert metadata.name == "seaweedfs"
    assert metadata.storage_type == StorageType.OBJECT
    assert StorageProtocol.S3 in metadata.protocols
    assert StorageCapability.VERSIONING in metadata.capabilities


def test_storage_provider_metadata_defaults() -> None:
    metadata = StorageProviderMetadata(
        name="ceph-rgw",
        display_name="Ceph RGW",
        storage_type=StorageType.OBJECT,
    )

    assert metadata.description == ""
    assert metadata.protocols == frozenset()
    assert metadata.capabilities == frozenset()


@pytest.mark.parametrize(
    "name",
    ["", "SeaweedFS", "seaweed fs", "123storage", "-storage"],
)
def test_storage_provider_metadata_rejects_invalid_name(
    name: str,
) -> None:
    with pytest.raises(ValidationError):
        StorageProviderMetadata(
            name=name,
            display_name="Invalid provider",
            storage_type=StorageType.OBJECT,
        )


@pytest.mark.parametrize("display_name", ["", " ", "   "])
def test_storage_provider_metadata_rejects_empty_display_name(
    display_name: str,
) -> None:
    with pytest.raises(ValidationError):
        StorageProviderMetadata(
            name="invalid-provider",
            display_name=display_name,
            storage_type=StorageType.OBJECT,
        )
