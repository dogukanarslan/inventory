# Feature Specification: Containerized Development Environment

**Feature Branch**: `004-docker-build`

**Created**: 2026-12-06

**Status**: Draft

**Input**: User description: "Create a docker build for this project. It has to connect with postgresql database in the compose file. I'm planning to use it with dev containers. You decide the details like image and compose name."

## Clarifications

### Session 2026-12-06

- Q: Should database schema changes be applied automatically when the stack starts, or should the developer run them as a separate documented step? → A: Applied automatically at startup — wait for the database, run migrations, then start the server.
- Q: Should the environment automatically create a usable administrator account on first start? → A: No seeding — the developer creates an administrator through a documented step.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Start the API and Database Together (Priority: P1)

A developer clones the project and brings up the whole application stack with a single command. The application is built into a container image, starts alongside the PostgreSQL database defined in the same compose stack, connects to it, and becomes reachable from the host so the API can be exercised.

**Why this priority**: This is the core of the request. Without a working application container that talks to the database service, none of the other developer-experience goals can be met.

**Independent Test**: From a clean checkout with a prepared environment file, run the documented start command once and confirm the API responds to a request while the database service is running and the application reports a healthy database connection.

**Acceptance Scenarios**:

1. **Given** a clean checkout and a prepared environment file, **When** the developer runs the documented start command, **Then** the application image is built, the application and database services start, and the API is reachable from the host.
2. **Given** the running stack, **When** the application starts before the database is ready, **Then** the application waits and retries until the database accepts connections instead of failing permanently.
3. **Given** the running stack, **When** the developer requests an API endpoint, **Then** the response is served using data from the PostgreSQL service, not from a local or in-memory database.
4. **Given** the running stack, **When** the developer stops the stack, **Then** both the application and database services stop cleanly.

---

### User Story 2 - Open the Project in a Dev Container (Priority: P2)

A developer opens the project in a dev container. The container is built from the same container definition used for the stack, includes the language runtime and all pinned project dependencies plus the linting/formatting tooling, connects to the database service, and provides a working shell so the developer can run project commands without installing anything on the host.

**Why this priority**: The user explicitly plans to use the project with dev containers. A dev container that matches the application runtime and reaches the database delivers most of the day-to-day developer value.

**Independent Test**: Open the repository in a dev container, then from inside it run a project management command and confirm it succeeds and communicates with the database service.

**Acceptance Scenarios**:

1. **Given** a developer with the dev container tooling installed, **When** they open the project in a dev container, **Then** the container builds and starts with the project runtime and dependencies already available.
2. **Given** the dev container is running, **When** the developer runs a project management command, **Then** the command executes successfully and can reach the database service.
3. **Given** the dev container is running, **When** the developer edits source files on the host, **Then** the changes are visible inside the container without rebuilding the image.
4. **Given** the dev container is running, **When** the developer runs the configured formatter and linter, **Then** both are available and operate on the project.

---

### User Story 3 - Keep Configuration and Data Safe Across Restarts (Priority: P3)

A developer configures the stack through environment settings rather than hardcoded values. Database contents survive stopping, starting, and rebuilding containers, and no secret values are committed to the repository.

**Why this priority**: Persistence and configuration hygiene are required for the environment to be usable over time, but they depend on the stack from Story 1 already working.

**Independent Test**: Create data through the application, stop and rebuild the stack, and confirm the data is still present; then inspect the repository and confirm no real secret values are present.

**Acceptance Scenarios**:

1. **Given** the stack has stored data, **When** the developer stops and restarts the stack, **Then** the stored data is still present.
2. **Given** the stack has stored data, **When** the developer rebuilds the application image and restarts the stack, **Then** the stored data is still present.
3. **Given** a fresh checkout, **When** the developer inspects the repository and example configuration, **Then** only placeholder values are present and all required settings are documented.
4. **Given** a required setting is missing, **When** the developer starts the stack, **Then** the failure is reported clearly enough to identify the missing setting.

---

### User Story 4 - Run Management Tasks Inside the Environment (Priority: P4)

A developer applies database changes and performs other project management tasks from inside the containerized environment, so the database schema is ready before the API serves requests.

**Why this priority**: Schema readiness makes the environment actually usable, but it is a follow-on to having the stack and dev container working.

**Independent Test**: Start a fresh stack and confirm the required database schema is applied automatically before the API serves requests.

**Acceptance Scenarios**:

1. **Given** a fresh database, **When** the developer starts the stack with the documented single command, **Then** the required database schema is applied automatically before the API depends on it.
2. **Given** the running environment, **When** the developer runs a management task, **Then** it executes against the database service and its result is reflected in the running application.
3. **Given** a developer who prefers not to use containers, **When** they follow the existing local workflow, **Then** it continues to work unchanged.
4. **Given** a fresh stack with no user accounts, **When** the developer follows the documented administrator-creation step inside the environment, **Then** they can authenticate to the API and the admin site.

---

### Edge Cases

- The database service is still starting when the application container starts; the application must retry rather than crash permanently.
- The database service is unreachable or credentials are wrong; the failure must be clearly reported and the app must not serve requests against an incomplete database silently.
- A database schema migration fails at startup; the application must stop with a clear error instead of serving requests against a partially migrated schema.
- A required environment setting is absent or empty; startup must fail with a clear message naming the setting.
- The host port chosen for the API or database is already in use; the stack must report the conflict rather than starting partially.
- The application must reach the database by its service name inside the compose network, while a developer running on the host uses the host mapping; the configuration must distinguish these.
- Database data must survive container removal and image rebuilds via persistent storage.
- The stack must work on common development platforms and both major CPU architectures.
- Rebuilding the image must not require re-downloading all dependencies every time when nothing relevant changed.
- Secrets must never appear in committed files, build output, or the example configuration.
- A fresh environment contains no user accounts; authenticated use requires the developer to create an administrator through the documented step.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The project MUST provide a container image definition that installs the project's pinned runtime dependencies on a pinned, reproducible base.
- **FR-002**: The compose configuration MUST define both the application service and the PostgreSQL database service in a single stack.
- **FR-003**: The application service MUST build from the project's container image definition rather than relying on a developer's host installation.
- **FR-004**: The application MUST connect to the database service over the compose network using the service name and environment-provided credentials.
- **FR-005**: The database MUST NOT be reachable by the application through a hardcoded host address that only works outside the compose network.
- **FR-006**: The application MUST wait for, or retry connecting to, the database until it is available, failing clearly only after a reasonable retry budget.
- **FR-007**: The compose stack MUST expose the API on a host port and the database on a host port for developer use.
- **FR-008**: Database contents MUST persist across stopping, starting, and rebuilding via dedicated persistent storage.
- **FR-009**: All configuration MUST come from environment settings; no credentials or secrets may be hardcoded in the container definition, compose configuration, or committed files.
- **FR-010**: The project MUST provide an example environment file documenting every required setting with placeholder values, consistent with the settings the application actually reads.
- **FR-011**: The project MUST provide a dev container configuration that builds from the same container image definition and joins the same compose stack as the application.
- **FR-012**: The dev container MUST include the project runtime, pinned dependencies, and the configured formatter/linter.
- **FR-013**: The dev container MUST make host source changes visible inside the container without an image rebuild.
- **FR-014**: The developer MUST be able to run project management commands from inside the containerized environment, including applying database schema changes.
- **FR-015**: The environment MUST apply the required database schema automatically during startup — after the database is available and before the API begins serving requests — and MUST fail startup with a clear error rather than serve against an unprepared schema.
- **FR-016**: Starting the full environment MUST be achievable with a single documented command, and opening the dev container with a single documented action.
- **FR-017**: The container image MUST rebuild efficiently, reusing cached layers when dependency inputs are unchanged.
- **FR-018**: The environment MUST work on common developer operating systems and on both major CPU architectures.
- **FR-019**: The existing non-containerized development workflow and project commands MUST remain usable.
- **FR-020**: The project MUST document how to create an administrator account inside the environment and MUST NOT create any user account automatically.

### Key Entities *(include if feature involves data)*

- **Application Container**: The runtime environment for the project, built from the project's container image definition. Contains the runtime and pinned dependencies, connects to the database service, and serves the API.
- **Database Service**: The PostgreSQL service defined in the compose stack. Holds application data durably, exposes a host port for developer tools, and is addressed by the application via its service name.
- **Environment Configuration**: The set of settings (secret key, debug flag, allowed hosts, database name/user/password/host/port) supplied through environment files or the environment, with committed placeholder documentation only.
- **Dev Container**: The developer workspace built from the same image definition and compose stack, providing the runtime, dependencies, tooling, and source access for day-to-day work.
- **Persistent Database Storage**: Durable storage mounted into the database service so data survives restarts and rebuilds.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A developer can go from a clean checkout to a responding API in three or fewer documented commands and under ten minutes.
- **SC-002**: On a clean machine, the application and database start together and the API responds to a request within 90 seconds of starting the stack.
- **SC-003**: One hundred percent of data written through the application is still present after stopping, restarting, and rebuilding the stack.
- **SC-004**: A developer can open the dev container and successfully run a project management command against the database with zero manual host installations.
- **SC-005**: Zero real secret values appear in the repository, example configuration, or build output.
- **SC-006**: The documented start and dev container flows succeed on at least two common developer platforms, covering both major CPU architectures.
- **SC-007**: Starting the stack when the database is slow to become ready still results in a running API on the first attempt, without manual intervention.
- **SC-008**: Rebuilding the application image after changing only source files completes without re-downloading the project's dependencies.

## Assumptions

- The existing `docker-compose.yml` is extended rather than replaced; the compose project is named `inventory-api`, the application image is named `inventory-api`, and the PostgreSQL service keeps its existing `db` name and `postgres:17` image.
- The application image uses the official Python 3.13 slim image (matching the project's Python 3.13 target) and is a development-oriented single-stage image, not a hardened production image.
- The application runs the Django development server with live reload in this environment; a production-grade server and multi-stage hardening are out of scope.
- The API is exposed on host port `8000`; PostgreSQL remains on host port `5433` (mapped to the standard database port inside the compose network).
- The application reaches PostgreSQL through the `db` service name with database port `5432` inside the compose network, while host tooling uses `localhost:5433`.
- A `.env` file is created from the example file by the developer and is never committed; real values stay local.
- Database schema changes are applied automatically on application startup, after the database is reachable and before the server begins serving, so the environment is usable immediately after starting; a failed migration stops startup so the API never runs against an unprepared schema.
- Dev container support targets the widely used VS Code Dev Containers / Open Dev Container conventions and reuses the same compose stack.
- The existing `.env.example` may be corrected so its variable names match what the application actually reads; synchronizing these is treated as part of this feature.
- Per the project constitution, no new runtime dependencies are introduced without discussion; dev container and tooling additions that are not Python runtime dependencies are acceptable.
- Automated tests for the container environment are out of scope, consistent with the current project guidance.
- No users, sample data, or other seed content are created automatically; the developer creates an administrator through a documented step before authenticated use.
