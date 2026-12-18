"""PAKEBO profile management commands."""

import typer

from pakebo.cli.output import print_info, print_table
from pakebo.profiles.builtins import create_default_registry

profile_app = typer.Typer(
    name="profile",
    help="Discover and inspect available PAKEBO profiles.",
    no_args_is_help=True,
)


@profile_app.command(name="list")
def list_profiles() -> None:
    """List all available PAKEBO profiles."""
    registry = create_default_registry()
    profiles = registry.list()

    if not profiles:
        print_info("No profiles available.")
        return

    rows = [
        (profile.name, profile.display_name, profile.description)
        for profile in profiles
    ]

    print_table(
        title="PAKEBO PROFILES",
        columns=["NAME", "DISPLAY NAME", "DESCRIPTION"],
        rows=rows,
    )

    count = len(profiles)
    label = "profile" if count == 1 else "profiles"
    print_info(f"{count} {label} available.")
