"""Shared Rich console instance and visual theme for PAKEBO."""

from rich.console import Console
from rich.theme import Theme

PAKEBO_THEME = Theme(
    {
        "brand": "bold bright_cyan",
        "info": "cyan",
        "success": "bold green",
        "warning": "bold yellow",
        "error": "bold red",
        "muted": "dim",
    }
)

console = Console(theme=PAKEBO_THEME)
