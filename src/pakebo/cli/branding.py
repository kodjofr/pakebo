"""PAKEBO CLI branding and first-run experience."""

from importlib.resources import files
from pathlib import Path

from rich.text import Text

from pakebo.cli.console import console

PROJECT_CONFIG = "pakebo.yaml"
STATE_DIRECTORY = ".pakebo"
BRANDING_MARKER = ".branding_shown"


def find_project_root(start_directory: Path | None = None) -> Path | None:
    """Find the nearest parent directory containing pakebo.yaml."""
    current_directory = (start_directory or Path.cwd()).resolve()

    for directory in (current_directory, *current_directory.parents):
        if (directory / PROJECT_CONFIG).is_file():
            return directory

    return None


def load_ascii_banner() -> str:
    """Load the ASCII banner from the packaged text resource."""
    return (
        files("pakebo.cli")
        .joinpath("assets", "pakebo_banner.txt")
        .read_text(encoding="utf-8")
    )


def show_first_run_banner(
    start_directory: Path | None = None,
) -> bool:
    """Display the banner once when PAKEBO is first used inside a project."""
    project_root = find_project_root(start_directory)

    if project_root is None:
        return False

    state_directory = project_root / STATE_DIRECTORY
    marker_file = state_directory / BRANDING_MARKER

    try:
        banner = load_ascii_banner()
        state_directory.mkdir(exist_ok=True)
        marker_file.touch(exist_ok=False)
    except FileExistsError:
        return False
    except OSError:
        return False

    console.print(Text(banner.rstrip(), style="brand"))
    return True
