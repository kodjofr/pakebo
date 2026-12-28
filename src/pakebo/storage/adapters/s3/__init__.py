"""Generic S3-compatible storage adapter."""

from pakebo.storage.adapters.s3.models import (
    S3AddressingStyle,
    S3StorageSettings,
)
from pakebo.storage.adapters.s3.provider import S3Provider

__all__ = [
    "S3AddressingStyle",
    "S3Provider",
    "S3StorageSettings",
]
