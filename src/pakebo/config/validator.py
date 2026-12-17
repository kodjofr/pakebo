"""PAKEBO configuration validation services."""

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

    def __init__(self, issues: list[ConfigValidationIssue]) -> None:
        self.issues = tuple(issues)
        self.errors = self.issues

        details = "\n".join(
            f"- [{issue.error_type}] {issue.path}: {issue.message}"
            for issue in self.issues
        )

        super().__init__(f"Configuration validation failed:\n{details}")

    def to_dict(self) -> dict[str, Any]:
        """Return structured validation diagnostics."""
        return {
            "message": str(self),
            "errors": [issue.to_dict() for issue in self.issues],
        }


def _convert_pydantic_errors(
    errors: list[ErrorDetails],
) -> list[ConfigValidationIssue]:
    """Convert Pydantic errors into PAKEBO validation issues."""
    return [
        ConfigValidationIssue(
            location=error["loc"],
            message=error["msg"],
            error_type=error["type"],
        )
        for error in errors
    ]


def _validate_module_dependencies(
    config: PakeboConfig,
) -> list[ConfigValidationIssue]:
    """Validate module dependency references, activation and graph cycles."""
    issues: list[ConfigValidationIssue] = []

    for module_name, module in config.modules.items():
        for index, dependency in enumerate(module.depends_on):
            location = ("modules", module_name, "depends_on", index)

            if dependency == module_name:
                issues.append(
                    ConfigValidationIssue(
                        location=location,
                        message=f"Module '{module_name}' cannot depend on itself.",
                        error_type="self_dependency",
                    )
                )
                continue

            if dependency not in config.modules:
                issues.append(
                    ConfigValidationIssue(
                        location=location,
                        message=(
                            f"Module '{module_name}' depends on undeclared "
                            f"module '{dependency}'."
                        ),
                        error_type="missing_dependency",
                    )
                )
                continue

            if module.enabled and not config.modules[dependency].enabled:
                issues.append(
                    ConfigValidationIssue(
                        location=location,
                        message=(
                            f"Enabled module '{module_name}' depends on "
                            f"disabled module '{dependency}'."
                        ),
                        error_type="disabled_dependency",
                    )
                )

    # Detect cycles using depth-first search.
    states: dict[str, int] = {}
    stack: list[str] = []

    for module_name in config.modules:
        if states.get(module_name, 0) != 0:
            continue

        def visit(current: str) -> None:
            states[current] = 1
            stack.append(current)

            for index, dependency in enumerate(config.modules[current].depends_on):
                if dependency not in config.modules or dependency == current:
                    continue

                dependency_state = states.get(dependency, 0)

                if dependency_state == 1:
                    cycle_start = stack.index(dependency)
                    cycle = stack[cycle_start:] + [dependency]

                    issues.append(
                        ConfigValidationIssue(
                            location=(
                                "modules",
                                current,
                                "depends_on",
                                index,
                            ),
                            message=(
                                "Circular module dependency detected: "
                                f"{' -> '.join(cycle)}."
                            ),
                            error_type="circular_dependency",
                        )
                    )
                elif dependency_state == 0:
                    visit(dependency)

            stack.pop()
            states[current] = 2

        visit(module_name)

    return issues


def validate_config(data: dict[str, Any]) -> PakeboConfig:
    """Validate configuration structure and module dependencies."""
    try:
        config = PakeboConfig.model_validate(data)
    except ValidationError as exc:
        issues = _convert_pydantic_errors(exc.errors())
        raise ConfigValidationError(issues) from exc

    dependency_issues = _validate_module_dependencies(config)

    if dependency_issues:
        raise ConfigValidationError(dependency_issues)

    return config


def load_and_validate_config(path: str | Path) -> PakeboConfig:
    """Load a YAML configuration file and validate its contents."""
    data = load_yaml_config(path)
    return validate_config(data)
