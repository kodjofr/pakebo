# ADR-0001: Adopt a Modular Monolith Architecture

- **Status:** Accepted
- **Date:** 2026-12-16
- **Decision makers:** PAKEBO project maintainers

## 1. Context

Pakebo is an open-source Python framework designed to help data teams build, deploy, configure, govern and operate modern data platforms.

The framework must integrate multiple technologies across different functional domains, including:

- Data ingestion
- Storage and Lakehouse
- Data transformation
- Workflow orchestration
- Data quality
- Data catalog and lineage
- Observability
- Security
- Data serving
- Deployment management

Pakebo must support both on-premises and cloud environments.

Its architecture must therefore provide:

- Clear separation of responsibilities.
- Extensibility through providers and adapters.
- Independence from specific external technologies.
- Testability and maintainability.
- A progressive path from an MVP to a broader framework.

At the same time, the initial development team and project scope do not justify the operational complexity of a distributed microservices architecture.

## 2. Decision

We adopt a **Modular Monolith architecture**, inspired by **Hexagonal Architecture (Ports and Adapters)**.

The initial implementation will be delivered as a single Python package, organized into clearly separated architectural layers.

The architecture consists of:

1. **Interfaces:** CLI initially, with Python SDK, REST API and Web UI as future interfaces.
2. **Application Layer:** use cases and application services coordinating framework operations.
3. **Core:** domain models, configuration, validation, registries and extension contracts.
4. **Infrastructure:** technical implementations and adapters for external systems.
5. **Modules:** functional capabilities of the data platform.

External technologies will be integrated through explicit provider adapters and contracts.

The Core must not depend on concrete infrastructure implementations.

## 3. Alternatives Considered

### 3.1 Microservices Architecture

Each major capability would be implemented and deployed as an independent service.

**Advantages:**
- Independent deployment and scaling.
- Strong service isolation.
- Independent technology choices.

**Disadvantages:**
- Higher operational complexity.
- Distributed communication and failure management.
- More infrastructure requirements.
- Unnecessary overhead for the initial development stage.

**Decision:** Rejected for the initial implementation.

### 3.2 Traditional Monolithic Architecture

All functionalities would be implemented in a single application without strict internal module boundaries.

**Advantages:**
- Simple initial development.
- Straightforward deployment.
- Low operational overhead.

**Disadvantages:**
- Risk of tight coupling.
- Difficult long-term maintainability.
- Limited extensibility.
- Increasing complexity as capabilities grow.

**Decision:** Rejected because it does not provide sufficient architectural boundaries.

### 3.3 Modular Monolith with Hexagonal Architecture

A single deployable application with clearly separated modules, explicit contracts and replaceable infrastructure adapters.

**Advantages:**
- Lower operational complexity.
- Strong internal separation of concerns.
- Easier testing and maintenance.
- Extensible provider ecosystem.
- Progressive implementation.
- Potential evolution towards independently deployable components when justified.

**Decision:** Accepted.

## 4. Architectural Principles

The following principles are mandatory:

1. **Separation of concerns:** each layer has a clearly defined responsibility.
2. **Dependency inversion:** high-level business logic depends on abstractions, not concrete implementations.
3. **Provider independence:** external tools must remain replaceable.
4. **Explicit contracts:** modules communicate through defined interfaces.
5. **Configuration-driven behavior:** project configuration is declarative and validated.
6. **Testability:** components should be testable independently.
7. **Security by design:** security considerations apply across all layers.
8. **Progressive implementation:** the architecture may cover the full vision, but implementation must remain incremental.

## 5. Consequences

### Positive consequences

- PAKEBO starts with a simple deployment model.
- The framework can integrate multiple data technologies without embedding their internal engines.
- New providers can be introduced through adapters.
- Core functionality remains independent of deployment environments.
- The project can grow without requiring an immediate architectural rewrite.

### Trade-offs and constraints

- Module boundaries must be actively enforced.
- A single package can become tightly coupled if dependency rules are ignored.
- The project must maintain explicit interfaces between layers.
- Testing must cover both isolated modules and their integration.
- Independent scaling of modules is not an initial capability.

## 6. Initial Implementation Scope

The first MVP will focus on:

- Project initialization.
- Declarative YAML configuration.
- Configuration loading and validation.
- Profile management.
- Docker Compose generation.
- Basic deployment lifecycle management.

Advanced modules, additional deployment engines and graphical interfaces will be implemented progressively.

## 7. Review Conditions

This decision may be reconsidered if:

- Independent deployment of modules becomes a concrete requirement.
- Scaling constraints cannot be addressed within the modular monolith.
- Module boundaries become difficult to enforce.
- Operational or organizational requirements justify distributed services.

Any change to this decision must be documented in a new ADR.

## 8. References

- [PAKEBO Architecture Overview](../overview.md)
- [PAKEBO Development Conventions](../../development/conventions.md)