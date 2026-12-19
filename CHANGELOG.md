# Changelog

All notable changes to PAKEBO are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to Semantic Versioning.

## [0.1.1] - Unreleased

### Fixed

- Use an absolute public URL for the project logo so it renders in PyPI's package description.

## [0.1.0] - 2026-12-19

### Added

- Initial Python framework structure for building and managing modern data platforms.
- Declarative project configuration using YAML.
- JSON Schema validation for project configuration.
- Pydantic models for configuration validation and structured settings.
- Configuration loading and validation commands.
- Main command-line interface built with Typer and Rich.
- Project initialization with `pakebo init`.
- Profile registry and profile discovery commands.
- Starter platform profile.
- Docker Compose generation from platform profiles.
- `.env.example` generation for platform configuration.
- Platform lifecycle commands:
  - `pakebo up`
  - `pakebo down`
- Platform status inspection with `pakebo status`.
- Environment and platform diagnostics with `pakebo doctor`.
- First-run CLI branding with an ASCII banner.
- Project documentation, architecture overview, and Starter example.
- Unit and integration tests covering the complete project workflow.
- GitHub Actions CI workflow for automated testing, linting, formatting, type checking, and package builds.
- Automated PyPI release workflow using Trusted Publishing (OIDC).

### Technical

- Python 3.12+ support.
- Modular architecture designed around separation of concerns.
- Docker Compose as the initial deployment backend.
- Apache License 2.0.
