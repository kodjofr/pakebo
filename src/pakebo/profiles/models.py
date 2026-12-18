"""Data models for PAKEBO profiles."""

from typing import Annotated

from pydantic import ConfigDict, StringConstraints

from pakebo.config.models.base import PakeboBaseModel

ProfileName = Annotated[
    str,
    StringConstraints(
        strict=True,
        min_length=1,
        pattern=r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$",
    ),
]


class ProfileDefinition(PakeboBaseModel):
    """Immutable metadata describing a PAKEBO project profile."""

    model_config = ConfigDict(frozen=True)

    name: ProfileName
    display_name: str
    description: str
