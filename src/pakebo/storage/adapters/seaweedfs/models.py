"""Configuration models for SeaweedFS object storage."""

from pakebo.storage.adapters.s3.models import (
    S3AddressingStyle,
    S3StorageSettings,
)


class SeaweedFSStorageSettings(S3StorageSettings):
    """Connection settings for SeaweedFS S3-compatible storage."""

    endpoint_url: str = "http://seaweedfs:8333"
    addressing_style: S3AddressingStyle = S3AddressingStyle.PATH
