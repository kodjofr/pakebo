from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import ValidationError
from pydantic_core import ErrorDetails

from pakebo.config.loader import load_yaml_config
from pakebo.config.models import PakeboConfig


@dataclass(frozen=True, slots=True)
class ConfigValidationIssue:
    """Structured representation of a configuration validation issue."""

    location: tuple[str | int, ...]
    message: str
    error_type: str

    @property
    def path(self) -> str:
        """Return the error location as a dotted path."""
        return ".".join(str(part) for part in self.location)

    def to_dict(self) -> dict[str, Any]:
        """Convert the issue into a serializable dictionary."""
        return {
            "path": self.path,
            "location": list(self.location),
            "message": self.message,
            "type": self.error_type,
        }


class ConfigValidationError(ValueError):
    """Raised when a PAKEBO configuration fails validation."""

    def __init__(self, errors: list[ErrorDetails]) -> None:
        self.errors = errors
        self.issues = tuple(
            ConfigValidationIssue(
                location=error["loc"],
                message=error["msg"],
                error_type=error["type"],
            )
            for error in errors
        )

        details = "\n".join(f"- {issue.path}: {issue.message}" for issue in self.issues)

        super().__init__(f"Configuration validation failed:\n{details}")

    def to_dict(self) -> dict[str, Any]:
        """Return structured validation diagnostics."""
        return {
            "message": str(self),
            "errors": [issue.to_dict() for issue in self.issues],
        }


def validate_config(data: dict[str, Any]) -> PakeboConfig:
    """Validate raw configuration data against the PAKEBO configuration model."""
    try:
        return PakeboConfig.model_validate(data)
    except ValidationError as exc:
        raise ConfigValidationError(exc.errors()) from exc


def load_and_validate_config(path: str | Path) -> PakeboConfig:
    """Load a YAML configuration file and validate its contents."""
    data = load_yaml_config(path)
    return validate_config(data)
