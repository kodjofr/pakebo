"""Render a Docker Compose file from PAKEBO module configurations."""

from collections.abc import Callable, Mapping

import yaml

type ServiceDefinition = dict[str, object]
type VolumeDefinition = dict[str, dict[str, object]]
type ModuleConfig = Mapping[str, object]
type ModuleSettings = Mapping[str, object]

type ProviderRenderer = Callable[
    [ModuleSettings],
    tuple[ServiceDefinition, VolumeDefinition],
]

# Keep this version explicit and update it deliberately when upgrading MinIO.
DEFAULT_MINIO_IMAGE = "minio/minio:RELEASE.2025-04-22T22-12-26Z"

# Keep this version explicit and update it deliberately when upgrading SeaweedFS.
DEFAULT_SEAWEEDFS_IMAGE = "chrislusf/seaweedfs:4.59"


class ComposeGenerationError(ValueError):
    """Raised when a profile cannot be rendered as Docker Compose."""


def _render_minio(
    settings: ModuleSettings,
) -> tuple[ServiceDefinition, VolumeDefinition]:
    """Render the MinIO service from its module settings."""
    image = settings.get("image", DEFAULT_MINIO_IMAGE)

    if not isinstance(image, str) or not image.strip():
        raise ComposeGenerationError(
            "MinIO setting 'image' must be a non-empty string."
        )

    if image.endswith(":latest"):
        raise ComposeGenerationError(
            "MinIO image must use an explicit version, not the 'latest' tag."
        )

    service: ServiceDefinition = {
        "image": image,
        "command": 'server /data --console-address ":9001"',
        "ports": ["9000:9000", "9001:9001"],
        "environment": {
            "MINIO_ROOT_USER": "${MINIO_ROOT_USER:?Set MINIO_ROOT_USER in .env}",
            "MINIO_ROOT_PASSWORD": (
                "${MINIO_ROOT_PASSWORD:?Set MINIO_ROOT_PASSWORD in .env}"
            ),
        },
        "volumes": ["minio-data:/data"],
    }

    return service, {"minio-data": {}}


def _render_seaweedfs(
    settings: ModuleSettings,
) -> tuple[ServiceDefinition, VolumeDefinition]:
    """Render the SeaweedFS service from its module settings."""
    image = settings.get("image", DEFAULT_SEAWEEDFS_IMAGE)

    if not isinstance(image, str) or not image.strip():
        raise ComposeGenerationError(
            "SeaweedFS setting 'image' must be a non-empty string."
        )

    if image.endswith(":latest"):
        raise ComposeGenerationError(
            "SeaweedFS image must use an explicit version, not the 'latest' tag."
        )

    service: ServiceDefinition = {
        "image": image,
        "command": ["mini", "-dir=/data"],
        "ports": ["8333:8333"],
        "environment": {
            "AWS_ACCESS_KEY_ID": (
                "${SEAWEEDFS_ACCESS_KEY_ID:?Set SEAWEEDFS_ACCESS_KEY_ID in .env}"
            ),
            "AWS_SECRET_ACCESS_KEY": (
                "${SEAWEEDFS_SECRET_ACCESS_KEY:"
                "?Set SEAWEEDFS_SECRET_ACCESS_KEY in .env}"
            ),
        },
        "volumes": ["seaweedfs-data:/data"],
    }

    return service, {"seaweedfs-data": {}}


_PROVIDER_RENDERERS: dict[str, ProviderRenderer] = {
    "minio": _render_minio,
    "seaweedfs": _render_seaweedfs,
}


def generate_compose(
    project_name: str,
    modules: Mapping[str, ModuleConfig],
) -> str:
    """Render Docker Compose YAML for the enabled modules."""
    services: dict[str, ServiceDefinition] = {}
    volumes: VolumeDefinition = {}

    for module_name, module_config in modules.items():
        if not module_config.get("enabled"):
            continue

        provider = module_config.get("provider")

        if not isinstance(provider, str) or not provider.strip():
            raise ComposeGenerationError(
                f"Module '{module_name}' is enabled without a valid provider."
            )

        renderer = _PROVIDER_RENDERERS.get(provider)

        if renderer is None:
            raise ComposeGenerationError(
                f"Provider '{provider}' cannot be rendered to Docker Compose."
            )

        raw_settings = module_config.get("settings", {})

        if not isinstance(raw_settings, Mapping):
            raise ComposeGenerationError(
                f"Settings for module '{module_name}' must be a mapping."
            )

        service, service_volumes = renderer(raw_settings)

        # A provider can be shared only if it produces the same service.
        if provider in services:
            if services[provider] != service:
                raise ComposeGenerationError(
                    f"Provider '{provider}' is configured differently "
                    "by multiple modules."
                )
        else:
            services[provider] = service

        for volume_name, volume_config in service_volumes.items():
            if volume_name in volumes and volumes[volume_name] != volume_config:
                raise ComposeGenerationError(
                    f"Volume '{volume_name}' has conflicting configurations."
                )

            volumes[volume_name] = volume_config

    if not services:
        raise ComposeGenerationError(
            "No enabled module can be rendered to Docker Compose."
        )

    document: dict[str, object] = {
        "name": project_name,
        "services": services,
        "volumes": volumes,
    }

    rendered = yaml.safe_dump(
        document,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )

    if not isinstance(rendered, str):
        raise ComposeGenerationError("Docker Compose rendering produced no content.")

    return rendered
