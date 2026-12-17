from pathlib import Path
from typing import Any

import pytest

from pakebo.config import (
    ConfigFileNotFoundError,
    ConfigFormatError,
    ConfigLoadError,
)
from pakebo.config.validator import (
    ConfigValidationError,
    load_and_validate_config,
    validate_config,
)

ROOT_DIR = Path(__file__).resolve().parents[1]
EXAMPLE_CONFIG = ROOT_DIR / "examples" / "pakebo.yaml"


def valid_config() -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "project": {
            "name": "my-data-platform",
            "version": "0.1.0",
            "description": "Test data platform",
        },
        "environment": "development",
        "profile": "starter",
        "deployment": {
            "provider": "docker-compose",
            "project_name": "my-data-platform",
            "settings": {},
        },
        "modules": {
            "storage": {
                "enabled": True,
                "provider": "minio",
                "settings": {},
            }
        },
    }


def test_validate_config_returns_pakebo_config() -> None:
    config = validate_config(valid_config())

    assert config.project.name == "my-data-platform"
    assert config.environment == "development"
    assert config.profile == "starter"


def test_validate_config_rejects_invalid_environment() -> None:
    data = valid_config()
    data["environment"] = "invalid"

    with pytest.raises(ConfigValidationError):
        validate_config(data)


def test_validate_config_rejects_missing_required_field() -> None:
    data = valid_config()
    del data["project"]

    with pytest.raises(ConfigValidationError):
        validate_config(data)


def test_validate_config_rejects_empty_modules() -> None:
    data = valid_config()
    data["modules"] = {}

    with pytest.raises(ConfigValidationError):
        validate_config(data)


def test_validation_error_contains_field_details() -> None:
    data = valid_config()
    data["environment"] = "invalid"

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    assert exc_info.value.errors
    assert "environment" in str(exc_info.value)


def test_load_and_validate_config_loads_example() -> None:
    config = load_and_validate_config(EXAMPLE_CONFIG)

    assert config.project.name == "my-data-platform"


def test_load_and_validate_config_propagates_missing_file_error(
    tmp_path: Path,
) -> None:
    path = tmp_path / "missing.yaml"

    with pytest.raises(ConfigFileNotFoundError):
        load_and_validate_config(path)


def test_load_and_validate_config_propagates_yaml_format_error(
    tmp_path: Path,
) -> None:
    path = tmp_path / "invalid.yaml"
    path.write_text("project: [invalid", encoding="utf-8")

    with pytest.raises(ConfigFormatError):
        load_and_validate_config(path)


def test_load_and_validate_config_propagates_read_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = tmp_path / "config.yaml"
    path.write_text("{}", encoding="utf-8")

    from pakebo.config import validator

    def raise_os_error(_: str | Path) -> dict[str, Any]:
        raise ConfigLoadError("Read error")

    monkeypatch.setattr(validator, "load_yaml_config", raise_os_error)

    with pytest.raises(ConfigLoadError):
        load_and_validate_config(path)


def test_validation_error_exposes_structured_issues() -> None:
    data = valid_config()
    data["environment"] = "invalid"

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    issue = exc_info.value.issues[0]

    assert issue.location == ("environment",)
    assert issue.path == "environment"
    assert issue.message
    assert issue.error_type == "literal_error"


def test_validation_error_can_be_converted_to_dict() -> None:
    data = valid_config()
    data["environment"] = "invalid"

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    result = exc_info.value.to_dict()

    assert "message" in result
    assert len(result["errors"]) == 1
    assert result["errors"][0]["path"] == "environment"
    assert result["errors"][0]["type"] == "literal_error"


def test_validation_issue_is_immutable() -> None:
    data = valid_config()
    data["environment"] = "invalid"

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    issue = exc_info.value.issues[0]

    with pytest.raises(AttributeError):
        issue.message = "Modified message"  # type: ignore[misc]


def test_valid_module_dependency_is_accepted() -> None:
    data = valid_config()
    data["modules"] = {
        "storage": {
            "enabled": True,
            "provider": "minio",
            "settings": {},
        },
        "ingestion": {
            "enabled": True,
            "provider": "airbyte",
            "settings": {},
            "depends_on": ["storage"],
        },
    }

    config = validate_config(data)

    assert config.modules["ingestion"].depends_on == ["storage"]


def test_valid_dependency_chain_is_accepted() -> None:
    data = valid_config()
    data["modules"] = {
        "storage": {
            "enabled": True,
            "provider": "minio",
            "settings": {},
        },
        "transformation": {
            "enabled": True,
            "provider": "dbt",
            "settings": {},
            "depends_on": ["storage"],
        },
        "orchestration": {
            "enabled": True,
            "provider": "airflow",
            "settings": {},
            "depends_on": ["transformation"],
        },
    }

    config = validate_config(data)

    assert len(config.modules) == 3


def test_undeclared_dependency_has_precise_diagnostic() -> None:
    data = valid_config()
    data["modules"]["ingestion"] = {
        "enabled": True,
        "provider": "airbyte",
        "settings": {},
        "depends_on": ["unknown"],
    }

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    issue = exc_info.value.issues[0]

    assert issue.path == "modules.ingestion.depends_on.0"
    assert issue.error_type == "missing_dependency"


def test_enabled_module_cannot_depend_on_disabled_module() -> None:
    data = valid_config()
    data["modules"] = {
        "storage": {
            "enabled": False,
            "provider": None,
            "settings": {},
        },
        "ingestion": {
            "enabled": True,
            "provider": "airbyte",
            "settings": {},
            "depends_on": ["storage"],
        },
    }

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    issue = exc_info.value.issues[0]

    assert issue.path == "modules.ingestion.depends_on.0"
    assert issue.error_type == "disabled_dependency"


def test_disabled_module_can_depend_on_disabled_module() -> None:
    data = valid_config()
    data["modules"] = {
        "storage": {
            "enabled": False,
            "provider": None,
            "settings": {},
        },
        "ingestion": {
            "enabled": False,
            "provider": None,
            "settings": {},
            "depends_on": ["storage"],
        },
    }

    config = validate_config(data)

    assert config.modules["ingestion"].enabled is False


def test_module_cannot_depend_on_itself() -> None:
    data = valid_config()
    data["modules"]["storage"]["depends_on"] = ["storage"]

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    issue = exc_info.value.issues[0]

    assert issue.path == "modules.storage.depends_on.0"
    assert issue.error_type == "self_dependency"


@pytest.mark.parametrize(
    ("modules", "expected_path"),
    [
        (
            {
                "storage": {
                    "enabled": True,
                    "provider": "minio",
                    "settings": {},
                    "depends_on": ["ingestion"],
                },
                "ingestion": {
                    "enabled": True,
                    "provider": "airbyte",
                    "settings": {},
                    "depends_on": ["storage"],
                },
            },
            "modules.ingestion.depends_on.0",
        ),
        (
            {
                "storage": {
                    "enabled": True,
                    "provider": "minio",
                    "settings": {},
                    "depends_on": ["transformation"],
                },
                "ingestion": {
                    "enabled": True,
                    "provider": "airbyte",
                    "settings": {},
                    "depends_on": ["storage"],
                },
                "transformation": {
                    "enabled": True,
                    "provider": "dbt",
                    "settings": {},
                    "depends_on": ["ingestion"],
                },
            },
            "modules.ingestion.depends_on.0",
        ),
    ],
    ids=["two-module-cycle", "three-module-cycle"],
)
def test_circular_module_dependencies_have_precise_diagnostic(
    modules: dict[str, Any],
    expected_path: str,
) -> None:
    data = valid_config()
    data["modules"] = modules

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    cycle_issues = [
        issue
        for issue in exc_info.value.issues
        if issue.error_type == "circular_dependency"
    ]

    assert len(cycle_issues) == 1
    assert cycle_issues[0].path == expected_path
    assert "Circular module dependency" in cycle_issues[0].message


def test_multiple_dependency_errors_are_aggregated() -> None:
    data = valid_config()
    data["modules"] = {
        "storage": {
            "enabled": False,
            "provider": None,
            "settings": {},
        },
        "ingestion": {
            "enabled": True,
            "provider": "airbyte",
            "settings": {},
            "depends_on": ["unknown"],
        },
        "serving": {
            "enabled": True,
            "provider": "clickhouse",
            "settings": {},
            "depends_on": ["storage"],
        },
    }

    with pytest.raises(ConfigValidationError) as exc_info:
        validate_config(data)

    diagnostics = {(issue.path, issue.error_type) for issue in exc_info.value.issues}

    assert diagnostics == {
        ("modules.ingestion.depends_on.0", "missing_dependency"),
        ("modules.serving.depends_on.0", "disabled_dependency"),
    }
