"""Services for initializing new PAKEBO projects."""

from pathlib import Path
from typing import Literal

import yaml

from pakebo.config.models import INITIAL_MODULES
from pakebo.config.validator import validate_config
from pakebo.profiles.starter import build_starter_modules

ProjectProfile = Literal["starter", "data-platform", "lakehouse", "custom"]

MODULE_ORDER = (
    "storage",
    "ingestion",
    "transformation",
    "orchestration",
    "quality",
    "catalog",
    "observability",
    "security",
    "serving",
)

PROJECT_README = """# {project_name}

A data platform initialized with PAKEBO.

## Configuration

The `pakebo.yaml` file contains the project configuration.

## Validate the configuration

```bash
pakebo validate pakebo.yaml
```

## Next steps

Customize the modules and their providers according to your platform requirements.
"""

PROJECT_GITIGNORE = """# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/

# Environment variables
.env
.env.*

# IDE
.idea/
.vscode/

# OS
.DS_Store
Thumbs.db
"""


def initialize_project(
    project_name: str,
    destination: str | Path = ".",
    profile: ProjectProfile = "starter",
    description: str | None = None,
) -> Path:
    """Generate a new PAKEBO project in the destination directory."""
    if profile == "starter":
        modules = build_starter_modules()
    else:
        modules = {
            module_name: {
                "enabled": module_name == "storage",
                "provider": "minio" if module_name == "storage" else None,
                "settings": {},
            }
            for module_name in MODULE_ORDER
            if module_name in INITIAL_MODULES
        }

    project_metadata: dict[str, str] = {
        "name": project_name,
        "version": "0.1.0",
    }

    if description is not None:
        project_metadata["description"] = description

    config_data: dict[str, object] = {
        "schema_version": "1.0",
        "project": project_metadata,
        "environment": "development",
        "profile": profile,
        "deployment": {
            "provider": "docker-compose",
            "project_name": project_name,
            "settings": {},
        },
        "modules": modules,
    }

    validate_config(config_data)

    parent_directory = Path(destination).expanduser()
    parent_directory.mkdir(parents=True, exist_ok=True)

    project_directory = parent_directory / project_name
    project_directory.mkdir(parents=False, exist_ok=False)

    try:
        config_content = yaml.safe_dump(
            config_data,
            allow_unicode=True,
            sort_keys=False,
            default_flow_style=False,
        )

        (project_directory / "pakebo.yaml").write_text(
            config_content,
            encoding="utf-8",
        )
        (project_directory / "README.md").write_text(
            PROJECT_README.format(project_name=project_name),
            encoding="utf-8",
        )
        (project_directory / ".gitignore").write_text(
            PROJECT_GITIGNORE,
            encoding="utf-8",
        )
    except OSError:
        import shutil

        shutil.rmtree(project_directory, ignore_errors=True)
        raise

    return project_directory
