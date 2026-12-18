"""PAKEBO project initialization command."""

from pathlib import Path

import typer

from pakebo.cli.console import console
from pakebo.cli.output import print_info, print_success
from pakebo.config.validator import ConfigValidationError
from pakebo.core.project_initializer import ProjectProfile, initialize_project
from pakebo.deployment.compose import ComposeGenerationError

PROJECT_NAME_ARGUMENT = typer.Argument(
    ...,
    help="Name of the project to initialize.",
)

PROFILE_OPTION = typer.Option(
    "starter",
    "--profile",
    "-p",
    help="Project profile: starter, data-platform, lakehouse or custom.",
)

PATH_OPTION = typer.Option(
    Path("."),
    "--path",
    "-d",
    help="Parent directory where the project will be created.",
)

DESCRIPTION_OPTION = typer.Option(
    None,
    "--description",
    help="Optional project description.",
)


def init_command(
    project_name: str = PROJECT_NAME_ARGUMENT,
    profile: ProjectProfile = PROFILE_OPTION,
    path: Path = PATH_OPTION,
    description: str | None = DESCRIPTION_OPTION,
) -> None:
    """Initialize a new PAKEBO project."""
    try:
        project_directory = initialize_project(
            project_name=project_name,
            destination=path,
            profile=profile,
            description=description,
        )
    except FileExistsError:
        console.print(
            f"[error]Project directory already exists: {path / project_name}[/]"
        )
        raise typer.Exit(code=1) from None
    except ConfigValidationError as exc:
        console.print(f"[error]Invalid project configuration:[/]\n{exc}")
        raise typer.Exit(code=1) from exc
    except ComposeGenerationError as exc:
        console.print(f"[error]Could not generate Docker Compose:[/]\n{exc}")
        raise typer.Exit(code=1) from exc
    except OSError as exc:
        console.print(f"[error]Could not initialize project: {exc}[/]")
        raise typer.Exit(code=1) from exc

    print_success(f"Project '{project_name}' initialized successfully.")
    print_info(f"Location: {project_directory.resolve()}")
    print_info(f"Profile: {profile}")
    print_info("Generated files:")
    print_info("  - pakebo.yaml")
    print_info("  - docker-compose.yml")
    print_info("  - .env.example")
    print_info("  - README.md")
    print_info("  - .gitignore")
    print_info("Next step: copy .env.example to .env and configure your variables.")
