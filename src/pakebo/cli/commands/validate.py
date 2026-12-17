"""Configuration validation command."""

from pathlib import Path

import typer

from pakebo.cli.output import (
    print_error,
    print_info,
    print_success,
    print_table,
)
from pakebo.config.loader import (
    ConfigFileNotFoundError,
    ConfigFormatError,
    ConfigLoadError,
)
from pakebo.config.validator import (
    ConfigValidationError,
    load_and_validate_config,
)

CONFIG_PATH_ARGUMENT = typer.Argument(
    ...,
    exists=True,
    file_okay=True,
    dir_okay=False,
    readable=True,
    help="Path to the PAKEBO YAML configuration file.",
)


def validate_config_command(
    config_path: Path = CONFIG_PATH_ARGUMENT,
) -> None:
    """Validate a PAKEBO YAML configuration file."""
    try:
        config = load_and_validate_config(config_path)

    except ConfigValidationError as exc:
        print_error("Configuration validation failed.")

        rows = [
            [
                issue.error_type,
                issue.path,
                issue.message,
            ]
            for issue in exc.issues
        ]

        print_table(
            "Configuration diagnostics",
            ["Type", "Location", "Message"],
            rows,
        )

        raise typer.Exit(code=1) from exc

    except (
        ConfigFileNotFoundError,
        ConfigFormatError,
        ConfigLoadError,
    ) as exc:
        print_error(f"Unable to load configuration: {exc}")
        raise typer.Exit(code=1) from exc

    print_success("Configuration is valid.")

    print_info(f"Project: {config.project.name}")
    print_info(f"Environment: {config.environment}")
    print_info(f"Profile: {config.profile}")
