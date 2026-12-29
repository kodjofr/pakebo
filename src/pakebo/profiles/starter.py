"""Starter profile: a minimal data platform."""

from typing import Any

from pakebo.config.models.module import INITIAL_MODULES

STARTER_MODULE_ORDER = (
    "storage",
    "ingestion",
    "transformation",
    "orchestration",
    "quality",
    "catalog",
    "observability",
    "security",
    "serving",
)

STARTER_ENABLED_MODULES = {
    "storage": "seaweedfs",
}


def build_starter_modules() -> dict[str, dict[str, bool | str | None | dict[Any, Any]]]:
    """Return the module configuration of a minimal data platform."""
    return {
        module_name: {
            "enabled": module_name in STARTER_ENABLED_MODULES,
            "provider": STARTER_ENABLED_MODULES.get(module_name),
            "settings": {},
        }
        for module_name in STARTER_MODULE_ORDER
        if module_name in INITIAL_MODULES
    }
