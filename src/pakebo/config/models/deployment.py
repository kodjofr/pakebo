"""Deployment configuration model."""

from typing import Annotated, Any

from pydantic import Field, StringConstraints, model_validator

from pakebo.config.models.base import PakeboBaseModel

DeploymentProjectName = Annotated[
    str,
    StringConstraints(
        strict=True,
        min_length=1,
        pattern=r"^[a-z0-9][a-z0-9_-]*$",
    ),
]


class DeploymentConfig(PakeboBaseModel):
    """Deployment provider and deployment-specific settings."""

    provider: str
    project_name: DeploymentProjectName | None = None
    settings: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def validate_deployment_input(cls, data: Any) -> Any:
        """Validate deployment provider and optional project name."""
        if isinstance(data, dict):
            if data.get("provider") != "docker-compose":
                raise ValueError(
                    "Unsupported deployment provider. "
                    "Supported provider: docker-compose."
                )

            if "project_name" in data and data["project_name"] is None:
                raise ValueError("project_name cannot be null.")

        return data
