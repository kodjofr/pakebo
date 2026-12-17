"""Root PAKEBO configuration model."""

from typing import Literal

from pydantic import field_validator

from pakebo.config.models.base import PakeboBaseModel
from pakebo.config.models.deployment import DeploymentConfig
from pakebo.config.models.module import (
    MODULE_NAME_PATTERN,
    ModuleConfig,
)
from pakebo.config.models.project import ProjectConfig


class PakeboConfig(PakeboBaseModel):
    """Complete PAKEBO project configuration."""

    schema_version: Literal["1.0"]
    project: ProjectConfig
    environment: Literal["development", "staging", "production"]
    profile: Literal["starter", "data-platform", "lakehouse", "custom"]
    deployment: DeploymentConfig
    modules: dict[str, ModuleConfig]

    @field_validator("modules")
    @classmethod
    def validate_modules(
        cls,
        modules: dict[str, ModuleConfig],
    ) -> dict[str, ModuleConfig]:
        """Require at least one module and validate module names."""
        if not modules:
            raise ValueError("At least one module must be configured.")

        invalid_names = [
            name for name in modules if not MODULE_NAME_PATTERN.fullmatch(name)
        ]

        if invalid_names:
            raise ValueError(f"Invalid module name(s): {', '.join(invalid_names)}")

        return modules
