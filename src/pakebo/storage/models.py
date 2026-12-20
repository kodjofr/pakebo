"""Shared models for storage providers."""

from enum import StrEnum
from typing import Annotated

from pydantic import Field, StringConstraints

from pakebo.config.models.base import PakeboBaseModel


class StorageType(StrEnum):
    """Supported storage categories."""

    OBJECT = "object"
    BLOCK = "block"
    FILE = "file"


class StorageProtocol(StrEnum):
    """Protocols supported by storage providers."""

    S3 = "s3"
    SWIFT = "swift"
    NFS = "nfs"
    SMB = "smb"
    CSI = "csi"


class StorageCapability(StrEnum):
    """Capabilities that a storage provider may expose."""

    VERSIONING = "versioning"
    OBJECT_LOCK = "object_lock"
    ENCRYPTION_AT_REST = "encryption_at_rest"
    ENCRYPTION_IN_TRANSIT = "encryption_in_transit"
    MULTI_SITE_REPLICATION = "multi_site_replication"
    ERASURE_CODING = "erasure_coding"
    LIFECYCLE_POLICIES = "lifecycle_policies"


NonEmptyString = Annotated[
    str,
    StringConstraints(strict=True, strip_whitespace=True, min_length=1),
]


class StorageProviderMetadata(PakeboBaseModel):
    """Descriptive metadata for a storage provider."""

    name: str = Field(min_length=1, pattern=r"^[a-z][a-z0-9_-]*$")
    display_name: NonEmptyString
    description: str = ""
    storage_type: StorageType
    protocols: frozenset[StorageProtocol] = Field(default_factory=frozenset)
    capabilities: frozenset[StorageCapability] = Field(default_factory=frozenset)
