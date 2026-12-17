"""Reusable output components for the PAKEBO CLI."""

from collections.abc import Iterable, Sequence

from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from pakebo.cli.console import console


def print_banner() -> None:
    """Display the PAKEBO application banner."""
    banner = Text("PAKEBO\n", style="brand", justify="center")
    banner.append("Data Platform Framework", style="muted")

    console.print(
        Panel(
            banner,
            border_style="brand",
            padding=(1, 4),
            expand=False,
        )
    )


def print_success(message: str) -> None:
    """Display a success message."""
    console.print(f"[success]✓[/] {message}")


def print_info(message: str) -> None:
    """Display an informational message."""
    console.print(f"[info]ℹ[/] {message}")


def print_warning(message: str) -> None:
    """Display a warning message."""
    console.print(f"[warning]⚠[/] {message}")


def print_error(message: str) -> None:
    """Display an error message."""
    console.print(f"[error]✗[/] {message}")


def print_panel(title: str, content: str) -> None:
    """Display content inside a styled panel."""
    console.print(
        Panel(
            content,
            title=title,
            border_style="brand",
            expand=False,
        )
    )


def print_table(
    title: str,
    columns: Sequence[str],
    rows: Iterable[Sequence[str]],
) -> None:
    """Display tabular data using the PAKEBO visual theme."""
    if not columns:
        raise ValueError("A table must contain at least one column.")

    table = Table(
        title=title,
        header_style="brand",
        border_style="muted",
    )

    for column in columns:
        table.add_column(column, overflow="fold")

    for row in rows:
        if len(row) != len(columns):
            raise ValueError(
                "Each table row must contain the same number of values as columns."
            )

        table.add_row(*row)

    console.print(table)
