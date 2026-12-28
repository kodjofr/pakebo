"""Integration tests for PAKEBO configuration loading and validation."""

from pathlib import Path

from pakebo.config import PakeboConfig, load_yaml_config

ROOT_DIR = Path(__file__).resolve().parents[1]
EXAMPLE_CONFIG = ROOT_DIR / "examples" / "pakebo.yaml"


def test_load_and_validate_example_configuration() -> None:
    raw_config = load_yaml_config(EXAMPLE_CONFIG)

    config = PakeboConfig.model_validate(raw_config)

    assert config.project.name == "my-data-platform"
    assert config.project.version == "0.1.0"
    assert config.environment == "development"
    assert config.profile == "starter"
    assert config.deployment.provider == "docker-compose"

    assert len(config.modules) == 9
    assert config.modules["storage"].enabled is True
    assert config.modules["storage"].provider == "seaweedfs"
