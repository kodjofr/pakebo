import pytest
from pydantic import ValidationError

from pakebo.config.models import (
    INITIAL_MODULES,
    DeploymentConfig,
    ModuleConfig,
    PakeboConfig,
    ProjectConfig,
)

VALID_CONFIG: dict[str, object] = {
    "schema_version": "1.0",
    "project": {
        "name": "finance-platform",
        "version": "1.0.0",
        "description": "Finance data platform",
    },
    "environment": "development",
    "profile": "lakehouse",
    "deployment": {
        "provider": "docker-compose",
    },
    "modules": {
        "storage": {
            "enabled": True,
            "provider": "minio",
            "settings": {"bucket": "finance"},
        },
    },
}


def test_valid_configuration() -> None:
    config = PakeboConfig.model_validate(VALID_CONFIG)

    assert config.project.name == "finance-platform"
    assert config.environment == "development"
    assert config.profile == "lakehouse"
    assert config.modules["storage"].provider == "minio"


@pytest.mark.parametrize(
    "environment",
    ["development", "staging", "production"],
)
def test_all_supported_environments(environment: str) -> None:
    data = {**VALID_CONFIG, "environment": environment}

    config = PakeboConfig.model_validate(data)

    assert config.environment == environment


@pytest.mark.parametrize(
    "environment",
    ["mars", "test", "", "PRODUCTION"],
)
def test_invalid_environment(environment: str) -> None:
    data = {**VALID_CONFIG, "environment": environment}

    with pytest.raises(ValidationError):
        PakeboConfig.model_validate(data)


@pytest.mark.parametrize(
    "profile",
    ["starter", "data-platform", "lakehouse", "custom"],
)
def test_all_supported_profiles(profile: str) -> None:
    data = {**VALID_CONFIG, "profile": profile}

    config = PakeboConfig.model_validate(data)

    assert config.profile == profile


@pytest.mark.parametrize(
    "profile",
    ["enterprise", "default", "", "LAKEHOUSE"],
)
def test_invalid_profile(profile: str) -> None:
    data = {**VALID_CONFIG, "profile": profile}

    with pytest.raises(ValidationError):
        PakeboConfig.model_validate(data)


@pytest.mark.parametrize(
    "field",
    ["schema_version", "project", "environment", "profile", "deployment", "modules"],
)
def test_required_root_fields(field: str) -> None:
    data = {key: value for key, value in VALID_CONFIG.items() if key != field}

    with pytest.raises(ValidationError):
        PakeboConfig.model_validate(data)


def test_project_required_fields() -> None:
    with pytest.raises(ValidationError):
        ProjectConfig.model_validate({"name": "finance-platform"})

    with pytest.raises(ValidationError):
        ProjectConfig.model_validate({"version": "1.0.0"})


@pytest.mark.parametrize(
    "name",
    ["finance-platform", "pakebo", "data-platform-01"],
)
def test_valid_project_names(name: str) -> None:
    project = ProjectConfig(name=name, version="1.0.0")

    assert project.name == name


@pytest.mark.parametrize(
    "name",
    ["Finance-Platform", "finance_platform", "-finance", "finance-"],
)
def test_invalid_project_names(name: str) -> None:
    with pytest.raises(ValidationError):
        ProjectConfig(name=name, version="1.0.0")


@pytest.mark.parametrize(
    "version",
    ["1.0.0", "0.1.0", "2.3.4-beta.1"],
)
def test_valid_project_versions(version: str) -> None:
    project = ProjectConfig(name="finance-platform", version=version)

    assert project.version == version


@pytest.mark.parametrize(
    "version",
    ["1.0", "v1.0.0", "1.0.0.0", "latest"],
)
def test_invalid_project_versions(version: str) -> None:
    with pytest.raises(ValidationError):
        ProjectConfig(name="finance-platform", version=version)


def test_deployment_provider_is_required() -> None:
    with pytest.raises(ValidationError):
        DeploymentConfig.model_validate({})


def test_only_docker_compose_is_supported_for_deployment() -> None:
    with pytest.raises(ValidationError):
        DeploymentConfig(provider="kubernetes")


def test_deployment_settings_are_extensible() -> None:
    deployment = DeploymentConfig.model_validate(
        {
            "provider": "docker-compose",
            "settings": {
                "network": "pakebo-network",
                "custom_option": {"enabled": True},
            },
        }
    )

    assert deployment.settings["network"] == "pakebo-network"
    assert deployment.settings["custom_option"]["enabled"] is True


def test_initial_modules_are_registered() -> None:
    assert len(INITIAL_MODULES) == 9
    assert "storage" in INITIAL_MODULES
    assert "orchestration" in INITIAL_MODULES
    assert "serving" in INITIAL_MODULES


def test_custom_module_is_allowed() -> None:
    data = {
        **VALID_CONFIG,
        "modules": {
            "storage": {
                "enabled": True,
                "provider": "minio",
                "settings": {"bucket": "finance"},
            },
            "event-streaming": {
                "enabled": True,
                "provider": "kafka",
                "settings": {},
            },
        },
    }

    config = PakeboConfig.model_validate(data)

    assert config.modules["event-streaming"].provider == "kafka"


@pytest.mark.parametrize(
    "name",
    ["Storage-", "data__quality", "1storage", "Storage"],
)
def test_invalid_module_names_are_rejected(name: str) -> None:
    data = {
        **VALID_CONFIG,
        "modules": {
            name: {"enabled": True, "provider": "custom"},
        },
    }

    with pytest.raises(ValidationError):
        PakeboConfig.model_validate(data)


def test_enabled_module_requires_provider() -> None:
    with pytest.raises(ValidationError):
        ModuleConfig(enabled=True, provider=None, settings={})


def test_disabled_module_can_have_null_provider() -> None:
    module = ModuleConfig(
        enabled=False,
        provider=None,
        settings={},
    )

    assert module.enabled is False
    assert module.provider is None


def test_disabled_module_can_keep_provider() -> None:
    module = ModuleConfig(
        enabled=False,
        provider="minio",
        settings={},
    )

    assert module.provider == "minio"


def test_empty_provider_is_rejected() -> None:
    with pytest.raises(ValidationError):
        ModuleConfig(enabled=True, provider="", settings={})


def test_module_settings_are_extensible() -> None:
    module = ModuleConfig.model_validate(
        {
            "enabled": True,
            "provider": "minio",
            "settings": {
                "bucket": "finance",
                "region": "africa-west",
                "custom": {"retention_days": 90},
            },
        }
    )

    assert module.settings["bucket"] == "finance"
    assert module.settings["custom"]["retention_days"] == 90


def test_unknown_structural_fields_are_rejected() -> None:
    data = {
        **VALID_CONFIG,
        "unexpected": "value",
    }

    with pytest.raises(ValidationError):
        PakeboConfig.model_validate(data)


def test_module_unknown_structural_fields_are_rejected() -> None:
    with pytest.raises(ValidationError):
        ModuleConfig.model_validate(
            {
                "enabled": True,
                "provider": "minio",
                "unexpected": "value",
            }
        )


def test_boolean_is_not_coerced_from_string() -> None:
    with pytest.raises(ValidationError):
        ModuleConfig.model_validate(
            {
                "enabled": "true",
                "provider": "minio",
                "settings": {},
            }
        )


def test_schema_version_is_validated() -> None:
    data = {**VALID_CONFIG, "schema_version": "2.0"}

    with pytest.raises(ValidationError):
        PakeboConfig.model_validate(data)


def test_module_dependency_defaults_to_empty_list() -> None:
    module = ModuleConfig(
        enabled=True,
        provider="minio",
        settings={},
    )

    assert module.depends_on == []


def test_duplicate_module_dependencies_are_rejected() -> None:
    with pytest.raises(ValidationError, match="duplicate dependencies"):
        ModuleConfig.model_validate(
            {
                "enabled": True,
                "provider": "airbyte",
                "settings": {},
                "depends_on": ["storage", "storage"],
            }
        )
