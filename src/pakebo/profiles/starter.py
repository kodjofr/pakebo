"""Starter profile: a minimal data platform."""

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
    "storage": "minio",
}


def build_starter_modules() -> dict[str, dict[str, object]]:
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
