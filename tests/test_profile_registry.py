"""Tests for the PAKEBO profile registry."""

import pytest

from pakebo.profiles.models import ProfileDefinition
from pakebo.profiles.registry import (
    DuplicateProfileError,
    ProfileNotFoundError,
    ProfileRegistry,
)


def create_profile(
    name: str,
    display_name: str | None = None,
) -> ProfileDefinition:
    """Create a profile definition for testing."""
    return ProfileDefinition(
        name=name,
        display_name=display_name or name.title(),
        description=f"{name.title()} profile.",
    )


def test_register_profile() -> None:
    registry = ProfileRegistry()
    profile = create_profile("starter")

    registry.register(profile)

    assert registry.exists("starter")
    assert registry.get("starter") == profile


def test_register_duplicate_profile() -> None:
    registry = ProfileRegistry()
    profile = create_profile("starter")

    registry.register(profile)

    with pytest.raises(DuplicateProfileError):
        registry.register(profile)


def test_get_unknown_profile() -> None:
    registry = ProfileRegistry()

    with pytest.raises(ProfileNotFoundError):
        registry.get("unknown")


def test_list_profiles() -> None:
    registry = ProfileRegistry()
    starter = create_profile("starter")
    lakehouse = create_profile("lakehouse")

    registry.register(starter)
    registry.register(lakehouse)

    assert registry.list() == [starter, lakehouse]


def test_list_empty_registry() -> None:
    registry = ProfileRegistry()

    assert registry.list() == []


def test_exists_unknown_profile() -> None:
    registry = ProfileRegistry()

    assert registry.exists("unknown") is False


def test_register_rejects_different_profile_with_same_name() -> None:
    registry = ProfileRegistry()

    registry.register(create_profile("starter", "Starter"))

    with pytest.raises(DuplicateProfileError):
        registry.register(create_profile("starter", "Another Starter"))


def test_list_preserves_registration_order() -> None:
    registry = ProfileRegistry()
    names = ["starter", "lakehouse", "data-platform"]

    for name in names:
        registry.register(create_profile(name))

    assert [profile.name for profile in registry.list()] == names


def test_list_returns_independent_collection() -> None:
    registry = ProfileRegistry()
    registry.register(create_profile("starter"))

    profiles = registry.list()
    profiles.clear()

    assert registry.exists("starter")
    assert len(registry.list()) == 1
