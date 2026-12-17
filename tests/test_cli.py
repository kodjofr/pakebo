from pathlib import Path

from typer.testing import CliRunner

from pakebo.main import app

ROOT_DIR = Path(__file__).resolve().parents[1]
EXAMPLE_CONFIG = ROOT_DIR / "examples" / "pakebo.yaml"

runner = CliRunner()


def test_version_command() -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert "PAKEBO v0.1.0-dev" in result.stdout


def test_help_command() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "version" in result.stdout


def test_validate_command_with_valid_config() -> None:
    result = runner.invoke(app, ["validate", str(EXAMPLE_CONFIG)])

    assert result.exit_code == 0
    assert "Configuration is valid." in result.stdout
    assert "my-data-platform" in result.stdout
    assert "development" in result.stdout


def test_validate_command_with_invalid_config(tmp_path: Path) -> None:
    config_path = tmp_path / "invalid.yaml"
    config_path.write_text(
        """
schema_version: "1.0"
project: {}
environment: invalid
profile: starter
deployment:
  provider: docker-compose
  settings: {}
modules:
  storage:
    enabled: true
    provider: minio
    settings: {}
""",
        encoding="utf-8",
    )

    result = runner.invoke(app, ["validate", str(config_path)])

    assert result.exit_code == 1
    assert "Configuration validation failed." in result.output
    assert "environment" in result.output


def test_validate_command_displays_dependency_diagnostics(
    tmp_path: Path,
) -> None:
    config_path = tmp_path / "invalid_dependency.yaml"
    config_path.write_text(
        """
schema_version: "1.0"
project:
  name: finance-platform
  version: "1.0.0"
environment: development
profile: starter
deployment:
  provider: docker-compose
  settings: {}
modules:
  ingestion:
    enabled: true
    provider: airbyte
    settings: {}
    depends_on:
      - storage
""",
        encoding="utf-8",
    )

    result = runner.invoke(app, ["validate", str(config_path)])

    assert result.exit_code == 1
    assert "[missing_dependency]" in result.output
    assert "modules.ingestion.depends_on.0" in result.output
    assert "undeclared module 'storage'" in result.output
