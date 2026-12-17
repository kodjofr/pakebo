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
