"""Configuration models for S3-compatible storage."""

from enum import StrEnum
from typing import Annotated
from urllib.parse import urlsplit

from pydantic import (
    SecretStr,
    StringConstraints,
    field_validator,
    model_validator,
)

from pakebo.config.models.base import PakeboBaseModel

NonEmptyString = Annotated[
    str,
    StringConstraints(strict=True, strip_whitespace=True, min_length=1),
]


class S3AddressingStyle(StrEnum):
    """Addressing styles supported by S3-compatible services."""

    AUTO = "auto"
    PATH = "path"
    VIRTUAL = "virtual"


class S3StorageSettings(PakeboBaseModel):
    """Connection and storage settings for an S3-compatible service."""

    endpoint_url: str | None = None
    region: NonEmptyString = "us-east-1"
    bucket: NonEmptyString | None = None

    access_key_id: SecretStr | None = None
    secret_access_key: SecretStr | None = None

    verify_tls: bool = True
    addressing_style: S3AddressingStyle = S3AddressingStyle.AUTO


    @field_validator("addressing_style", mode="before")
    @classmethod
    def parse_addressing_style(
        cls,
        value: object,
    ) -> object:
        if isinstance(value, str):
            try:
                return S3AddressingStyle(value)
            except ValueError:
                return value
        return value

    @field_validator("endpoint_url")
    @classmethod
    def validate_endpoint_url(cls, value: str | None) -> str | None:
        """Validate the endpoint URL structure."""
        if value is None:
            return None

        value = value.strip()
        parsed = urlsplit(value)

        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError(
                "endpoint_url must be a valid HTTP or HTTPS URL."
            )

        if parsed.username or parsed.password:
            raise ValueError(
                "Credentials must not be embedded in endpoint_url."
            )

        if parsed.query or parsed.fragment:
            raise ValueError(
                "endpoint_url must not contain a query or fragment."
            )

        return value

    @model_validator(mode="after")
    def validate_credentials(self) -> "S3StorageSettings":
        """Ensure that credentials are supplied as a pair."""
        has_access_key = self.access_key_id is not None
        has_secret_key = self.secret_access_key is not None

        if has_access_key != has_secret_key:
            raise ValueError(
                "access_key_id and secret_access_key must be provided together."
            )

        if self.access_key_id is not None:
            if not self.access_key_id.get_secret_value().strip():
                raise ValueError("access_key_id must not be empty.")

        if self.secret_access_key is not None:
            if not self.secret_access_key.get_secret_value().strip():
                raise ValueError("secret_access_key must not be empty.")

        return self
