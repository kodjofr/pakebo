"""Built-in PAKEBO profile definitions."""

from pakebo.profiles.models import ProfileDefinition
from pakebo.profiles.registry import ProfileRegistry

BUILTIN_PROFILES = (
    ProfileDefinition(
        name="starter",
        display_name="Starter",
        description="Minimal data platform setup.",
    ),
    ProfileDefinition(
        name="data-platform",
        display_name="Data Platform",
        description="General-purpose data platform.",
    ),
    ProfileDefinition(
        name="lakehouse",
        display_name="Lakehouse",
        description="Modern data lakehouse architecture.",
    ),
    ProfileDefinition(
        name="custom",
        display_name="Custom",
        description="Customizable data platform setup.",
    ),
)


def create_default_registry() -> ProfileRegistry:
    """Create a registry populated with built-in profiles."""
    registry = ProfileRegistry()

    for profile in BUILTIN_PROFILES:
        registry.register(profile)

    return registry
