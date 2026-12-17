from io import StringIO

import pytest
from rich.console import Console

from pakebo.cli import output
from pakebo.cli.console import PAKEBO_THEME


@pytest.fixture
def captured_console(monkeypatch: pytest.MonkeyPatch) -> StringIO:
    stream = StringIO()
    test_console = Console(
        file=stream,
        theme=PAKEBO_THEME,
        force_terminal=False,
    )
    monkeypatch.setattr(output, "console", test_console)
    return stream


def test_print_banner(captured_console: StringIO) -> None:
    output.print_banner()

    assert "PAKEBO" in captured_console.getvalue()
    assert "Data Platform Framework" in captured_console.getvalue()


@pytest.mark.parametrize(
    ("function", "message", "expected"),
    [
        (output.print_success, "Operation completed", "✓"),
        (output.print_info, "Processing data", "ℹ"),
        (output.print_warning, "Configuration warning", "⚠"),
        (output.print_error, "Operation failed", "✗"),
    ],
)
def test_status_messages(
    captured_console: StringIO,
    function: object,
    message: str,
    expected: str,
) -> None:
    function(message)  # type: ignore[operator]

    result = captured_console.getvalue()

    assert expected in result
    assert message in result


def test_print_panel(captured_console: StringIO) -> None:
    output.print_panel("Configuration", "Project initialized")

    result = captured_console.getvalue()

    assert "Configuration" in result
    assert "Project initialized" in result


def test_print_table(captured_console: StringIO) -> None:
    output.print_table(
        "Configured modules",
        ["Module", "Provider"],
        [
            ["storage", "minio"],
            ["ingestion", "airbyte"],
        ],
    )

    result = captured_console.getvalue()

    assert "Configured modules" in result
    assert "storage" in result
    assert "minio" in result
    assert "ingestion" in result
    assert "airbyte" in result


def test_print_table_rejects_empty_columns() -> None:
    with pytest.raises(ValueError, match="at least one column"):
        output.print_table("Modules", [], [])


def test_print_table_rejects_invalid_row_width() -> None:
    with pytest.raises(ValueError, match="same number of values"):
        output.print_table(
            "Modules",
            ["Module", "Provider"],
            [["storage"]],
        )
