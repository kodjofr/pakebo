<p align="center">
  <img src="https://raw.githubusercontent.com/kodjofr/pakebo/main/docs/assets/pakebo-logo.png" alt="PAKEBO Logo" width="420">
</p>

<p align="center">
  An open-source Python framework for building, deploying,
  and managing modern data platforms.
</p>

Cloud-native. On-premises. Sovereign by design.

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.0-green)](https://github.com/kodjofr/pakebo)

## Overview

PAKEBO is an open-source framework designed to simplify how data teams
build, deploy, and operate modern data platforms.

Instead of reimplementing existing data technologies, PAKEBO provides
a unified interface for assembling infrastructure components through
declarative YAML configuration, reusable profiles, and a command-line
interface.

The framework targets organizations operating in cloud and on-premises
environments, with particular attention to data sovereignty, governance,
reproducibility, and operational control.

PAKEBO aims to provide a developer experience comparable to frameworks
such as Django and Spring Boot, but focused on data platform engineering.

## Current status

PAKEBO is under active development. Version 0.1.0 delivers the initial
project initialization, configuration, profile, deployment, and
platform lifecycle foundations.

### Available features

- Initialize projects from predefined profiles.
- Load and validate YAML configuration files.
- Discover built-in platform profiles.
- Generate Docker Compose configurations.
- Start and stop platforms through the CLI.
- Inspect container and platform status.
- Diagnose project configuration and execution environment.

### Current implementation scope

| Capability | Current implementation |
|---|---|
| CLI | Typer and Rich |
| Configuration | YAML, Pydantic, JSON Schema |
| Profiles | Starter, Data Platform, Lakehouse, Custom |
| Deployment | Docker Compose |
| Storage provider | SeaweedFS (Starter), MinIO |
| Lifecycle management | Up, down, status |
| Diagnostics | Doctor |
| Language | Python 3.12+ |

The framework architecture anticipates additional integrations,
including ingestion, transformation, orchestration, data quality,
catalog, lineage, observability, security, and serving.

These capabilities are not all implemented in version 0.1.0.

## Prerequisites

To use PAKEBO:

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/)
- Docker Engine
- Docker Compose plugin

Git is required to clone the repository.

## Installation

Clone the repository:

```bash
git clone https://github.com/kodjofr/pakebo.git
cd pakebo
```

Install the project and development dependencies:

```bash
uv sync
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Verify the CLI:

```bash
pakebo --help
pakebo version
```

Keep this virtual environment activated when working with projects
created by this local installation. The `pakebo` command will remain
available even after changing into a generated project directory.

## Quick Start

### 1. Initialize a project

Create a new platform project using the Starter profile:

```bash
uv run pakebo init my-data-platform
```

You can also specify a profile, destination directory, and description:

```bash
uv run pakebo init finance-platform \
  --profile starter \
  --path ./projects \
  --description "Finance data platform"
```

The command creates a project directory containing:

```text
my-data-platform/
├── .env.example
├── .gitignore
├── README.md
├── docker-compose.yml
└── pakebo.yaml
```

### 2. Configure environment variables

Enter the generated project directory:

```bash
cd my-data-platform
```

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and replace the default SeaweedFS secret with a strong value.

The Starter profile uses SeaweedFS as its default object storage provider.

Do not commit `.env` to version control.

### 3. Validate the configuration

```bash
pakebo validate pakebo.yaml
```

PAKEBO checks the YAML configuration against its configuration models
and validation rules.

### 4. Diagnose the project

```bash
pakebo doctor
```

The diagnostic command checks project configuration and the execution
environment, including Docker and Docker Compose availability.

### 5. Start the platform

```bash
pakebo up
```

PAKEBO uses Docker Compose to start the generated services.

### 6. Inspect platform status

```bash
pakebo status
```

The command displays the platform state and available container details.

### 7. Stop the platform

```bash
pakebo down
```

This stops the services managed by the generated Compose project.

## CLI Reference

| Command | Description |
|---|---|
| `pakebo version` | Display the installed PAKEBO version |
| `pakebo init` | Initialize a new project |
| `pakebo validate` | Validate a YAML configuration |
| `pakebo profile list` | List available profiles |
| `pakebo up` | Start the platform |
| `pakebo down` | Stop the platform |
| `pakebo status` | Display platform and container status |
| `pakebo doctor` | Diagnose the project and execution environment |

Use `--help` to inspect command arguments and options:

```bash
pakebo --help
pakebo init --help
pakebo validate --help
pakebo doctor --help
```

The `up`, `down`, and `status` commands operate on the project in the
current working directory. Run them from the directory containing
`docker-compose.yml`.

## Platform Profiles

PAKEBO currently provides four built-in profiles:

| Profile | Description |
|---|---|
| `starter` | Minimal data platform |
| `data-platform` | General-purpose data platform |
| `lakehouse` | Modern data lakehouse architecture |
| `custom` | Customizable data platform setup |

List the available profiles:

```bash
pakebo profile list
```

Select a profile during project initialization:

```bash
pakebo init analytics-platform --profile data-platform
```

In version 0.1.0, the Starter profile enables MinIO storage.
The other functional modules are represented in the configuration
but are not yet backed by deployment providers.

## Configuration

Each project contains a `pakebo.yaml` file.

Example:

```yaml
schema_version: "1.0"

project:
  name: my-data-platform
  version: "0.1.0"
  description: My first data platform

environment: development

profile: starter

deployment:
  provider: docker-compose
  project_name: my-data-platform
  settings: {}

modules:
  storage:
    enabled: true
    provider: seaweedfs
    settings: {}

  ingestion:
    enabled: false
    provider: null
    settings: {}

  transformation:
    enabled: false
    provider: null
    settings: {}

  orchestration:
    enabled: false
    provider: null
    settings: {}

  quality:
    enabled: false
    provider: null
    settings: {}

  catalog:
    enabled: false
    provider: null
    settings: {}

  observability:
    enabled: false
    provider: null
    settings: {}

  security:
    enabled: false
    provider: null
    settings: {}

  serving:
    enabled: false
    provider: null
    settings: {}
```

The configuration describes:

- Project metadata and version.
- Execution environment: development, staging, or production.
- Selected platform profile.
- Deployment provider and project name.
- Functional modules, providers, settings, and dependencies.

The configuration schema is versioned independently from the PAKEBO
package version.

The JSON Schema is available at `schemas/pakebo.schema.json`.

## Architecture

PAKEBO follows a modular monolith architecture inspired by
Hexagonal Architecture (Ports and Adapters).

The initial implementation separates responsibilities into:

- **CLI:** user-facing command-line interface.
- **Core:** configuration, validation, profiles, and domain logic.
- **Deployment:** Docker Compose generation and execution.
- **Profiles:** predefined platform configurations.
- **Infrastructure:** adapters to external technologies.

The Core is designed to remain independent of concrete infrastructure
providers. Deployment integrations implement the technical operations
required by the framework.

For more details, see
[Architecture Overview](docs/architecture/overview.md).

## Technology Ecosystem

PAKEBO is designed to progressively integrate established technologies:

| Capability | Planned integrations |
|---|---|
| Storage | SeaweedFS, MinIO, Apache Iceberg |
| Ingestion | Airbyte |
| Processing | Apache Spark |
| Query engine | Trino |
| Transformation | dbt |
| Orchestration | Apache Airflow |
| Data catalog | OpenMetadata |
| Observability | Prometheus, Grafana |
| Security | Keycloak, HashiCorp Vault |
| Deployment | Docker Compose, Kubernetes, Helm |

These integrations represent the project's technical direction,
not a guarantee that every integration is available in the current release.

## Development

Install development dependencies:

```bash
uv sync
```

Run the test suite:

```bash
uv run pytest
```

Run static analysis and formatting checks:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
```

## Roadmap

PAKEBO is developed incrementally.

- [x] Initial Python package and project structure
- [x] Configuration schema and models
- [x] YAML loading and validation
- [x] Main CLI and project initialization
- [x] Built-in profile registry
- [x] Docker Compose generation
- [x] Platform lifecycle commands
- [x] Platform status and diagnostics
- [x] Full workflow integration tests
- [ ] Expanded documentation and examples
- [ ] Additional infrastructure providers
- [ ] Data engineering integrations
- [ ] Data governance and observability capabilities
- [ ] Kubernetes and cloud deployment

## Contributing

Contributions, ideas, bug reports, and discussions are welcome.

Before submitting changes, run the test suite and all quality checks.

Please refer to [Development Conventions](docs/development/conventions.md).

## License

PAKEBO is licensed under the Apache License 2.0.
See [LICENSE](LICENSE) for details.

## Author

**François Xegbe**

Email: [contact@francoisxegbe.com](mailto:contact@francoisxegbe.com)

GitHub: [@kodjofr](https://github.com/kodjofr)
