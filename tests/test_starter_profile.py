"""Tests for the starter profile module layout."""

from pakebo.config.models.module import INITIAL_MODULES
from pakebo.profiles.builtins import create_default_registry
from pakebo.profiles.starter import (
    STARTER_MODULE_ORDER,
    build_starter_modules,
)


def test_starter_description() -> None:
    profile = create_default_registry().get("starter")

    assert profile.display_name == "Starter"
    assert profile.description == "Minimal data platform"


def test_starter_enables_only_storage() -> None:
    modules = build_starter_modules()

    assert list(modules) == [
        name for name in STARTER_MODULE_ORDER if name in INITIAL_MODULES
    ]
    assert modules["storage"] == {
        "enabled": True,
        "provider": "seaweedfs",
        "settings": {},
    }

    for module_name, module_config in modules.items():
        if module_name == "storage":
            continue

        assert module_config == {
            "enabled": False,
            "provider": None,
            "settings": {},
        }
