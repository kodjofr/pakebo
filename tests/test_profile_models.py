"""Tests for PAKEBO profile models."""

import pytest
from pydantic import ValidationError

from pakebo.profiles.models import ProfileDefinition


def test_valid_profile_definition() -> None:
    profile = ProfileDefinition(
        name="data-platform",
        display_name="Data Platform",
        description="A general-purpose data platform.",
    )

    assert profile.name == "data-platform"
    assert profile.display_name == "Data Platform"
    assert profile.description == "A general-purpose data platform."


@pytest.mark.parametrize(
    "name",
    ["Starter", "data_platform", "-starter", "starter-", "1starter", ""],
)
def test_invalid_profile_name(name: str) -> None:
    with pytest.raises(ValidationError):
        ProfileDefinition(
            name=name,
            display_name="Starter",
            description="A starter profile.",
        )


def test_profile_definition_rejects_extra_fields() -> None:
    with pytest.raises(ValidationError):
        ProfileDefinition(
            name="starter",
            display_name="Starter",
            description="A starter profile.",
            provider="minio",
        )


def test_profile_definition_is_immutable() -> None:
    profile = ProfileDefinition(
        name="starter",
        display_name="Starter",
        description="A starter profile.",
    )

    with pytest.raises(ValidationError):
        profile.name = "lakehouse"  # type: ignore[misc]
