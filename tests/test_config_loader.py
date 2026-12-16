from pathlib import Path

import pytest

from pakebo.config import (
    ConfigFileNotFoundError,
    ConfigFormatError,
    ConfigLoadError,
    load_yaml_config,
)


def test_load_valid_yaml_configuration(tmp_path: Path) -> None:
    config_file = tmp_path / "pakebo.yaml"
    config_file.write_text(
        """
project:
  name: my-data-platform
  version: "0.1.0"
environment: development
""",
        encoding="utf-8",
    )

    config = load_yaml_config(config_file)

    assert config["project"]["name"] == "my-data-platform"
    assert config["project"]["version"] == "0.1.0"
    assert config["environment"] == "development"


def test_load_yaml_configuration_from_string_path(tmp_path: Path) -> None:
    config_file = tmp_path / "pakebo.yaml"
    config_file.write_text("environment: development\n", encoding="utf-8")

    config = load_yaml_config(str(config_file))

    assert config == {"environment": "development"}


def test_missing_file_raises_file_not_found_error(tmp_path: Path) -> None:
    config_file = tmp_path / "missing.yaml"

    with pytest.raises(ConfigFileNotFoundError):
        load_yaml_config(config_file)


def test_invalid_yaml_raises_format_error(tmp_path: Path) -> None:
    config_file = tmp_path / "invalid.yaml"
    config_file.write_text("project: [invalid", encoding="utf-8")

    with pytest.raises(ConfigFormatError):
        load_yaml_config(config_file)


def test_empty_file_raises_format_error(tmp_path: Path) -> None:
    config_file = tmp_path / "empty.yaml"
    config_file.write_text("", encoding="utf-8")

    with pytest.raises(ConfigFormatError):
        load_yaml_config(config_file)


@pytest.mark.parametrize(
    "content",
    [
        "- item-one\n- item-two\n",
        "just-a-string\n",
        "42\n",
        "null\n",
    ],
)
def test_non_mapping_yaml_raises_format_error(
    tmp_path: Path,
    content: str,
) -> None:
    config_file = tmp_path / "non-mapping.yaml"
    config_file.write_text(content, encoding="utf-8")

    with pytest.raises(ConfigFormatError):
        load_yaml_config(config_file)


def test_directory_path_raises_load_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigLoadError):
        load_yaml_config(tmp_path)
