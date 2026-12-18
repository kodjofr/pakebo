"""Tests for PAKEBO profile CLI commands."""

import pytest
from typer.testing import CliRunner

from pakebo.main import app

runner = CliRunner()


def test_profile_list_displays_all_builtin_profiles() -> None:
    result = runner.invoke(app, ["profile", "list"])

    assert result.exit_code == 0
    assert "PAKEBO PROFILES" in result.output
    assert "starter" in result.output
    assert "data-platform" in result.output
    assert "lakehouse" in result.output
    assert "custom" in result.output
    assert "4 profiles available" in result.output


def test_profile_list_displays_profile_metadata() -> None:
    result = runner.invoke(app, ["profile", "list"])

    assert result.exit_code == 0
    assert "Starter" in result.output
    assert "Data Platform" in result.output
    assert "Minimal data platform setup." in result.output


def test_profile_help() -> None:
    result = runner.invoke(app, ["profile", "--help"])

    assert result.exit_code == 0
    assert "list" in result.output


def test_profile_list_help() -> None:
    result = runner.invoke(app, ["profile", "list", "--help"])

    assert result.exit_code == 0
    assert "List all available PAKEBO profiles." in result.output


def test_profile_list_handles_empty_registry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from pakebo.cli.commands import profile
    from pakebo.profiles.registry import ProfileRegistry

    monkeypatch.setattr(
        profile,
        "create_default_registry",
        ProfileRegistry,
    )

    result = runner.invoke(app, ["profile", "list"])

    assert result.exit_code == 0
    assert "No profiles available." in result.output
    assert "PAKEBO PROFILES" not in result.output
