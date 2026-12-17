"""Base configuration model shared across PAKEBO models."""

from pydantic import BaseModel, ConfigDict


class PakeboBaseModel(BaseModel):
    """Base model enforcing strict configuration validation."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )
