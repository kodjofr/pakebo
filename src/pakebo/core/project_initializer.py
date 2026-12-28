"""Services for initializing new PAKEBO projects."""

import shutil
from pathlib import Path
from typing import Literal

import yaml

from pakebo.config.models import INITIAL_MODULES
from pakebo.config.validator import validate_config
from pakebo.deployment.compose import generate_compose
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
The `docker-compose.yml` file is generated from the selected profile.

## Environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure your environment variables.
Do not commit the `.env` file because it may contain sensitive information.

## Validate the configuration

```bash
pakebo validate pakebo.yaml
```

## Start the platform

```bash
docker compose up -d
```

## Stop the platform

```bash
docker compose down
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
!.env.example

# PAKEBO local state
.pakebo/

# IDE
.idea/
.vscode/

# OS
.DS_Store
Thumbs.db
"""

PROJECT_ENV_EXAMPLE = """# SeaweedFS configuration (Starter profile)
SEAWEEDFS_ACCESS_KEY_ID=admin
SEAWEEDFS_SECRET_ACCESS_KEY=change-this-secret

# MinIO configuration (other profiles)
MINIO_ROOT_USER=pakebo
MINIO_ROOT_PASSWORD=change-this-password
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
    compose_content = generate_compose(project_name, modules)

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

        project_files = {
            "pakebo.yaml": config_content,
            "docker-compose.yml": compose_content,
            "README.md": PROJECT_README.format(project_name=project_name),
            ".gitignore": PROJECT_GITIGNORE,
            ".env.example": PROJECT_ENV_EXAMPLE,
        }

        for filename, content in project_files.items():
            (project_directory / filename).write_text(
                content,
                encoding="utf-8",
            )

    except Exception:
        shutil.rmtree(project_directory, ignore_errors=True)
        raise

    return project_directory
