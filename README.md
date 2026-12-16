# PAKEBO

**An open-source Python framework for building, deploying, and managing modern data platforms.**

<p align="center">
  <strong>Cloud-native. On-premises. Sovereign by design.</strong>
</p>

---

## Overview

PAKEBO is an open-source framework designed to simplify the way data teams build, deploy, govern, and operate modern data platforms.

It provides a modular and declarative approach to assembling data infrastructure components through a unified developer experience.

Rather than reinventing existing data technologies, PAKEBO aims to integrate proven open-source tools into a consistent framework, reducing infrastructure complexity and accelerating data platform development.

PAKEBO is designed for organizations operating in both cloud and on-premises environments, with a particular focus on data sovereignty, governance, reproducibility, and operational control.

## Vision

Our vision is to make modern data platform engineering more accessible, standardized, and reproducible.

PAKEBO aims to provide a developer experience comparable to established application frameworks such as Django and Spring Boot, but specifically designed for data platform engineering.

With PAKEBO, data teams should be able to define their platform, configure its components, deploy infrastructure, and manage its lifecycle through a unified interface.

## Key Objectives

- **Modularity:** Integrate data infrastructure components through independent and extensible modules.
- **Declarative configuration:** Define data platforms using simple YAML configuration files.
- **Unified developer experience:** Manage platform operations through a single CLI and SDK.
- **Cloud and on-premises support:** Deploy platforms across different infrastructure environments.
- **Open-source ecosystem:** Leverage existing technologies through plugins and adapters.
- **Data sovereignty:** Enable organizations to maintain control over their data infrastructure.
- **Reproducibility:** Standardize platform configuration and deployment processes.

## Architecture

PAKEBO is designed around a modular architecture.

| Module | Responsibility |
|---|---|
| Core | Configuration, validation, module registry and framework internals |
| Ingestion | Data extraction and ingestion |
| Storage | Data lakes, warehouses and lakehouse infrastructure |
| Transformation | Data transformation and processing |
| Orchestration | Workflow scheduling and execution |
| Quality | Data quality checks and data contracts |
| Governance | Data catalog, metadata and lineage |
| Observability | Monitoring, logging and operational visibility |
| Security | Authentication, authorization and secrets management |
| Serving | Data access and exposure |

These modules represent the target architecture. They will be implemented progressively.

## Technology Ecosystem

PAKEBO intends to integrate with established open-source technologies, including:

| Capability | Potential integrations |
|---|---|
| Ingestion | Airbyte |
| Storage | MinIO, Apache Iceberg |
| Processing | Apache Spark |
| Query Engine | Trino |
| Transformation | dbt |
| Orchestration | Apache Airflow |
| Data Catalog | OpenMetadata |
| Observability | Prometheus, Grafana |
| Security | Keycloak, HashiCorp Vault |
| Deployment | Docker Compose, Kubernetes, Helm |

The integration ecosystem will evolve as the framework develops.

## Getting Started

> **Development status:** PAKEBO is currently under active development. The initial release is focused on the framework core and CLI foundations. Not all planned features are available yet.

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Git

### Clone the repository

```bash
git clone https://github.com/kodjofr/pakebo.git
cd pakebo
```

### Install dependencies

```bash
uv sync
```

### Run PAKEBO

```bash
uv run pakebo --help
uv run pakebo version
```

## Planned Developer Experience

The intended user experience is illustrated below. These commands describe the target interface and may not all be implemented yet.

```bash
# Initialize a new data platform project
pakebo init my-platform

# Apply a platform profile
pakebo profile apply starter

# Validate configuration
pakebo validate

# Deploy the platform
pakebo up

# Inspect platform status
pakebo status

# Diagnose platform environment
pakebo doctor

# Stop the platform
pakebo down
```

## Platform Profiles

PAKEBO plans to provide predefined profiles to simplify platform initialization.

| Profile | Purpose |
|---|---|
| Starter | Minimal data platform |
| Analytics | Analytics-oriented platform |
| Lakehouse | Modern lakehouse architecture |
| Sovereign | Self-hosted and sovereignty-oriented infrastructure |

Profiles will provide configurable combinations of modules and infrastructure components.

## Project Roadmap

PAKEBO is being developed incrementally.

- [x] Initial repository and Python package setup
- [ ] Core configuration engine
- [ ] YAML configuration validation
- [ ] CLI foundations
- [ ] Platform profile management
- [ ] Docker Compose deployment engine
- [ ] Platform lifecycle management
- [ ] Data engineering integrations
- [ ] Data governance capabilities
- [ ] Observability and security
- [ ] Kubernetes and cloud deployment

## Contributing

Contributions, ideas, bug reports, and discussions are welcome.

PAKEBO aims to build an open and collaborative ecosystem for data platform engineering.

Contribution guidelines will be published as the project matures.

## License

PAKEBO is licensed under the **Apache License 2.0**.

See the [LICENSE](LICENSE) file for details.

## Author

**PAKEBO** — Open-source Data Platform Framework.

GitHub: [@kodjofr](https://github.com/kodjofr)

---

*Building the foundations of modern, sovereign, and reproducible data platforms.*