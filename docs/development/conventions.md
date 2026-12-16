# Pakebo — Development Conventions

## 1. General Principles

Pakebo follows these development principles:

- Simplicity over unnecessary abstraction.
- Explicit contracts over implicit behavior.
- Modularity and separation of concerns.
- Testability and maintainability.
- Security by design.
- Backward compatibility whenever possible.

Do not introduce abstractions, modules or dependencies without a concrete requirement.

## 2. Technology Standards

| Component | Standard |
|---|---|
| Language | Python 3.12+ |
| Package management | uv |
| CLI | Typer |
| Data validation | Pydantic |
| Configuration format | YAML |
| Testing | pytest |
| Linting and formatting | Ruff |
| Static typing | mypy |

Dependencies must be justified and kept to a minimum.

## 3. Python Coding Standards

### Naming conventions

- Modules, functions and variables: `snake_case`
- Classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Private attributes and methods: prefix with `_`

### Code quality

- Follow PEP 8.
- Use a maximum line length of 88 characters.
- Add type annotations to public functions and methods.
- Prefer explicit and readable code.
- Avoid unnecessary complexity and duplicated logic.
- Use Pydantic models for structured configuration and validation.

### Static analysis

All code must pass:

- Ruff linting
- Ruff formatting
- mypy strict type checking

## 4. Architectural Rules

- CLI commands must delegate business operations to application services or use cases.
- Business logic must not be implemented directly in CLI commands.
- Core abstractions must remain independent of infrastructure implementations.
- External tools must be accessed through adapters.
- Modules must communicate through explicit contracts.
- Provider-specific logic must remain isolated from the Core.
- Do not create empty modules or packages without an implementation requirement.

## 5. Configuration Management

- Use `pakebo.yaml` as the primary project configuration file.
- Validate configuration before executing operations.
- Use explicit and documented configuration properties.
- Provide safe defaults where appropriate.
- Never silently ignore invalid configuration.
- Keep environment-specific values outside the application code.

## 6. Error Handling and Logging

- Use meaningful domain-specific exceptions.
- Avoid bare `except` clauses.
- Never silently swallow errors.
- Provide actionable error messages.
- Keep diagnostic output understandable for CLI users.

## 7. Testing Strategy

Tests are organized into three categories:

- `tests/unit/`: isolated component tests.
- `tests/integration/`: interactions between components and adapters.
- `tests/e2e/`: complete user workflows.

Testing requirements:

- New features must include relevant tests.
- Tests should be deterministic and reproducible.
- Avoid unnecessary external network dependencies.
- Use mocks or fakes for external systems when appropriate.
- Test observable behavior rather than implementation details.

## 8. Git and Contribution Workflow

Use Conventional Commits.

Examples:

- `feat(cli): add project initialization command`
- `fix(config): handle missing configuration file`
- `test(core): add configuration validation tests`
- `docs(architecture): document modular monolith design`
- `refactor(deployment): simplify compose generator`

Branch naming:

- `feature/<description>`
- `fix/<description>`
- `refactor/<description>`
- `docs/<description>`
- `test/<description>`
- `chore/<description>`

Changes should be focused and independently reviewable.

## 9. Security Requirements

- Never commit credentials, API keys, tokens or passwords.
- Never commit `.env` files containing secrets.
- Never commit real production datasets or confidential information.
- Keep sensitive configuration outside version control.
- Apply least-privilege principles when integrating external systems.

## 10. Documentation

- Technical documentation and code comments should be written in English.
- Public APIs and configuration properties must be documented.
- Architectural changes must be reflected in the architecture documentation.
- Significant architectural decisions should be recorded as ADRs.

## 11. Dependency Management

- Use `uv` to manage dependencies.
- Keep `uv.lock` synchronized with `pyproject.toml`.
- Avoid unnecessary dependencies.
- Prefer established, maintained libraries.
- Review security, licensing and maintenance status before introducing a dependency.

## 12. Operational Reliability

- Operations should be idempotent whenever possible.
- Failures must be explicit and diagnosable.
- Avoid destructive actions without explicit user intent.
- Validate prerequisites before executing deployment operations.