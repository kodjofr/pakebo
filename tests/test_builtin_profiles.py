"""Tests for PAKEBO built-in profiles."""

from pakebo.profiles.builtins import (
    BUILTIN_PROFILES,
    create_default_registry,
)


def test_default_registry_contains_all_builtin_profiles() -> None:
    registry = create_default_registry()

    assert [profile.name for profile in registry.list()] == [
        "starter",
        "data-platform",
        "lakehouse",
        "custom",
    ]


def test_builtin_profiles_have_expected_metadata() -> None:
    registry = create_default_registry()

    for profile in BUILTIN_PROFILES:
        registered_profile = registry.get(profile.name)
        assert registered_profile == profile
        assert registered_profile.display_name
        assert registered_profile.description


def test_default_registry_returns_independent_instances() -> None:
    first_registry = create_default_registry()
    second_registry = create_default_registry()

    first_registry.register(
        BUILTIN_PROFILES[0].model_copy(
            update={
                "name": "experimental",
                "display_name": "Experimental",
            }
        )
    )

    assert first_registry.exists("experimental")
    assert not second_registry.exists("experimental")
