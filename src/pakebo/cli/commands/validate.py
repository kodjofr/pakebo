from pathlib import Path

import typer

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
        typer.echo("Configuration validation failed.", err=True)

        for issue in exc.issues:
            typer.echo(
                f"  - [{issue.error_type}] {issue.path}: {issue.message}",
                err=True,
            )

        raise typer.Exit(code=1) from exc

    except (
        ConfigFileNotFoundError,
        ConfigFormatError,
        ConfigLoadError,
    ) as exc:
        typer.echo(f"Unable to load configuration: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.secho("Configuration is valid.", fg=typer.colors.GREEN)
    typer.echo(f"Project: {config.project.name}")
    typer.echo(f"Environment: {config.environment}")
    typer.echo(f"Profile: {config.profile}")
