"""SeaweedFS object storage adapter."""

from pakebo.storage.adapters.seaweedfs.models import SeaweedFSStorageSettings
from pakebo.storage.adapters.seaweedfs.provider import SeaweedFSProvider

__all__ = [
    "SeaweedFSProvider",
    "SeaweedFSStorageSettings",
]
