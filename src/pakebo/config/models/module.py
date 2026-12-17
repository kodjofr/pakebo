"""Data platform module configuration models."""

import re
from typing import Annotated, Any

from pydantic import Field, StringConstraints, field_validator, model_validator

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
    depends_on: list[str] = Field(default_factory=list)

    @field_validator("depends_on")
    @classmethod
    def validate_dependencies(cls, dependencies: list[str]) -> list[str]:
        """Validate dependency names and reject duplicate declarations."""
        invalid_names = [
            name for name in dependencies if not MODULE_NAME_PATTERN.fullmatch(name)
        ]

        if invalid_names:
            raise ValueError(f"Invalid dependency name(s): {', '.join(invalid_names)}")

        if len(dependencies) != len(set(dependencies)):
            raise ValueError("A module cannot declare duplicate dependencies.")

        return dependencies

    @model_validator(mode="after")
    def validate_provider(self) -> "ModuleConfig":
        """Require a provider when the module is enabled."""
        if self.enabled and self.provider is None:
            raise ValueError("An enabled module must define a provider.")

        return self
