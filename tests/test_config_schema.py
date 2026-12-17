import copy
import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator

ROOT_DIR = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT_DIR / "schemas" / "pakebo.schema.json"
CONFIG_PATH = ROOT_DIR / "examples" / "pakebo.yaml"


def load_schema() -> dict[str, Any]:
    with SCHEMA_PATH.open(encoding="utf-8") as file:
        data: Any = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("JSON Schema must be a JSON object.")

    return data


def load_config() -> dict[str, Any]:
    with CONFIG_PATH.open(encoding="utf-8") as file:
        data: Any = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError("PAKEBO configuration must be a YAML mapping.")

    return data


def test_schema_definition_is_valid() -> None:
    schema = load_schema()
    Draft202012Validator.check_schema(schema)


def test_example_configuration_is_valid() -> None:
    validator = Draft202012Validator(load_schema())
    config = load_config()

    assert validator.is_valid(config)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda config: config["modules"]["storage"].update(provider=None),
        lambda config: config.update(environment="testing"),
        lambda config: config.update(profile="enterprise"),
        lambda config: config.update(unknown_option=True),
    ],
    ids=[
        "enabled-module-without-provider",
        "invalid-environment",
        "invalid-profile",
        "unknown-root-property",
    ],
)
def test_invalid_configurations_are_rejected(mutation: Any) -> None:
    validator = Draft202012Validator(load_schema())
    config = copy.deepcopy(load_config())

    mutation(config)

    assert not validator.is_valid(config)


def test_custom_module_name_is_supported() -> None:
    validator = Draft202012Validator(load_schema())
    config = load_config()

    config["modules"]["streaming"] = {
        "enabled": True,
        "provider": "kafka",
        "settings": {},
    }

    assert validator.is_valid(config)


def test_disabled_module_can_have_no_provider() -> None:
    validator = Draft202012Validator(load_schema())
    config = load_config()

    assert validator.is_valid(config)


def test_unknown_module_property_is_rejected() -> None:
    validator = Draft202012Validator(load_schema())
    config = load_config()

    config["modules"]["storage"]["unknown_option"] = True

    assert not validator.is_valid(config)


@pytest.mark.parametrize(
    "module_name",
    ["invalid-", "invalid__", "InvalidModule"],
)
def test_invalid_module_names_are_rejected(module_name: str) -> None:
    validator = Draft202012Validator(load_schema())
    config = load_config()

    config["modules"][module_name] = {
        "enabled": False,
        "provider": None,
        "settings": {},
    }

    assert not validator.is_valid(config)


def test_module_dependencies_are_supported() -> None:
    validator = Draft202012Validator(load_schema())
    config = load_config()

    config["modules"]["storage"]["depends_on"] = []

    config["modules"]["ingestion"] = {
        "enabled": True,
        "provider": "airbyte",
        "settings": {},
        "depends_on": ["storage"],
    }

    assert validator.is_valid(config)


def test_module_dependencies_are_optional() -> None:
    validator = Draft202012Validator(load_schema())
    config = load_config()

    assert validator.is_valid(config)


@pytest.mark.parametrize(
    "dependencies",
    [
        ["storage", "storage"],
        ["InvalidModule"],
        ["invalid-"],
        [""],
        [123],
    ],
    ids=[
        "duplicate-dependency",
        "uppercase-module-name",
        "invalid-module-name",
        "empty-module-name",
        "non-string-dependency",
    ],
)
def test_invalid_module_dependencies_are_rejected(
    dependencies: list[object],
) -> None:
    validator = Draft202012Validator(load_schema())
    config = load_config()

    config["modules"]["storage"]["depends_on"] = dependencies

    assert not validator.is_valid(config)
