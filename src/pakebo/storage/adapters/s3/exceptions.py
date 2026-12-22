"""Exceptions raised by the S3 storage adapter."""


class S3ClientError(Exception):
    """Base exception for S3 client errors."""


class S3ConfigurationError(S3ClientError):
    """Raised when S3 client configuration is invalid."""


class S3ConnectionError(S3ClientError):
    """Raised when the S3 service cannot be reached."""
