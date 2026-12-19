"""End-to-end integration tests for the PAKEBO CLI workflow."""

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from pakebo.main import app

runner = CliRunner()


def test_full_project_workflow(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Test project initialization, validation, diagnostics and lifecycle."""
    project_name = "finance-platform"
    project_directory = tmp_path / project_name
    platform_started = False

    def fake_subprocess_run(
        args: list[str],
        *,
        cwd: str | Path | None = None,
        check: bool = False,
        capture_output: bool = False,
        text: bool = False,
        timeout: int | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Simulate Docker Compose commands and platform state."""
        nonlocal platform_started

        stdout = ""

        if args == ["docker", "compose", "version"]:
            stdout = "Docker Compose version v2.30.0"

        elif args == ["docker", "compose", "up", "-d"]:
            platform_started = True

        elif args == ["docker", "compose", "down"]:
            platform_started = False

        elif args == [
            "docker",
            "compose",
            "ps",
            "--all",
            "--format",
            "json",
        ]:
            if platform_started:
                container: dict[str, Any] = {
                    "ID": "container-123",
                    "Name": "finance-platform-minio-1",
                    "Service": "minio",
                    "State": "running",
                    "Health": "healthy",
                    "Publishers": [],
                }
                stdout = json.dumps(container)

        return subprocess.CompletedProcess(
            args=args,
            returncode=0,
            stdout=stdout,
            stderr="",
        )

    monkeypatch.setattr(
        "pakebo.core.doctor.shutil.which",
        lambda _: "/usr/bin/docker",
    )
    monkeypatch.setattr(
        "pakebo.deployment.compose_runner.subprocess.run",
        fake_subprocess_run,
    )

    # 1. Initialize a new project.
    init_result = runner.invoke(
        app,
        [
            "init",
            project_name,
            "--path",
            str(tmp_path),
            "--description",
            "Finance data platform",
        ],
    )

    assert init_result.exit_code == 0, init_result.output
    assert project_directory.is_dir()
    assert (project_directory / "pakebo.yaml").is_file()
    assert (project_directory / "docker-compose.yml").is_file()
    assert (project_directory / ".env.example").is_file()

    # 2. List available profiles.
    profile_result = runner.invoke(app, ["profile", "list"])

    assert profile_result.exit_code == 0, profile_result.output
    assert "starter" in profile_result.output

    # 3. Validate the generated configuration.
    validate_result = runner.invoke(
        app,
        ["validate", str(project_directory / "pakebo.yaml")],
    )

    assert validate_result.exit_code == 0, validate_result.output
    assert "Configuration is valid" in validate_result.output

    # 4. Run project diagnostics before starting the platform.
    doctor_result = runner.invoke(
        app,
        ["doctor", str(project_directory)],
    )

    assert doctor_result.exit_code == 0, doctor_result.output
    assert "PAKEBO Doctor" in doctor_result.output
    assert "diagnostics completed" in doctor_result.output

    # 5. Change to the project directory for lifecycle commands.
    monkeypatch.chdir(project_directory)

    # 6. Start the platform.
    up_result = runner.invoke(app, ["up"])

    assert up_result.exit_code == 0, up_result.output
    assert "started successfully" in up_result.output
    assert platform_started is True

    # 7. Verify the running platform.
    status_result = runner.invoke(app, ["status"])

    assert status_result.exit_code == 0, status_result.output
    assert "Running" in status_result.output
    assert "finance-platform-minio-1" in status_result.output

    # 8. Stop the platform.
    down_result = runner.invoke(app, ["down"])

    assert down_result.exit_code == 0, down_result.output
    assert "stopped successfully" in down_result.output
    assert platform_started is False

    # 9. Verify the platform is no longer running.
    final_status_result = runner.invoke(app, ["status"])

    assert final_status_result.exit_code == 0, final_status_result.output
    assert "No containers found" in final_status_result.output
