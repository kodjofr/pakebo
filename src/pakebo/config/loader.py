"""YAML configuration loading utilities."""

from pathlib import Path
from typing import Any

import yaml


class ConfigFileNotFoundError(FileNotFoundError):
    """Raised when the configuration file does not exist."""


class ConfigFormatError(ValueError):
    """Raised when the configuration file contains invalid YAML data."""


class ConfigLoadError(OSError):
    """Raised when the configuration file cannot be read."""


def load_yaml_config(path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file.

    Args:
        path: Path to the YAML configuration file.

    Returns:
        The configuration content as a dictionary.

    Raises:
        ConfigFileNotFoundError: If the file does not exist.
        ConfigFormatError: If the YAML content is invalid or is not a mapping.
        ConfigLoadError: If the file cannot be read.
    """
    config_path = Path(path)

    try:
        with config_path.open(encoding="utf-8") as file:
            data: Any = yaml.safe_load(file)

    except FileNotFoundError as exc:
        raise ConfigFileNotFoundError(
            f"Configuration file not found: {config_path}"
        ) from exc

    except yaml.YAMLError as exc:
        raise ConfigFormatError(
            f"Invalid YAML configuration in {config_path}: {exc}"
        ) from exc

    except UnicodeDecodeError as exc:
        raise ConfigFormatError(
            f"Configuration file is not valid UTF-8: {config_path}"
        ) from exc

    except OSError as exc:
        raise ConfigLoadError(
            f"Unable to read configuration file {config_path}: {exc}"
        ) from exc

    if not isinstance(data, dict):
        raise ConfigFormatError(
            f"Configuration file must contain a YAML mapping: {config_path}"
        )

    return data
