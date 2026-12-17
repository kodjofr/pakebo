"""Project configuration model."""

from typing import Annotated, Any

from pydantic import StringConstraints, model_validator

from pakebo.config.models.base import PakeboBaseModel

ProjectName = Annotated[
    str,
    StringConstraints(
        strict=True,
        min_length=1,
        pattern=r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
    ),
]

ProjectVersion = Annotated[
    str,
    StringConstraints(
        strict=True,
        pattern=(
            r"^[0-9]+\.[0-9]+\.[0-9]+"
            r"(?:-[0-9A-Za-z.-]+)?"
            r"(?:\+[0-9A-Za-z.-]+)?$"
        ),
    ),
]


class ProjectConfig(PakeboBaseModel):
    """Project identity and metadata."""

    name: ProjectName
    version: ProjectVersion
    description: str | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_null_description(cls, data: Any) -> Any:
        """Reject null when description is explicitly provided."""
        if isinstance(data, dict) and data.get("description", "") is None:
            raise ValueError("description must be a string when provided.")

        return data
