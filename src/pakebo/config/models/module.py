"""Data platform module configuration models."""

import re
from typing import Annotated, Any

from pydantic import StringConstraints, model_validator

from pakebo.config.models.base import PakeboBaseModel

ProviderName = Annotated[
    str,
    StringConstraints(
        strict=True,
        min_length=1,
    ),
]

INITIAL_MODULES = frozenset(
    {
        "storage",
        "ingestion",
        "transformation",
        "orchestration",
        "quality",
        "catalog",
        "observability",
        "security",
        "serving",
    }
)

MODULE_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9]*(?:[-_][a-z0-9]+)*$")


class ModuleConfig(PakeboBaseModel):
    """Configuration for an individual PAKEBO module."""

    enabled: bool
    provider: ProviderName | None
    settings: dict[str, Any]

    @model_validator(mode="after")
    def validate_provider(self) -> "ModuleConfig":
        """Require a provider when the module is enabled."""
        if self.enabled and self.provider is None:
            raise ValueError("An enabled module must define a provider.")

        return self
