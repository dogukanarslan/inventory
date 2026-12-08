# Tasks: Containerized Development Environment

**Input**: Design documents from `/specs/004-docker-build/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Not requested in the feature specification. No automated test tasks are included (project constitution places automated tests out of scope).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- Single Django project at repository root: `Dockerfile`, `docker-entrypoint.sh`, `docker-compose.yml`, `.env.example`, `.devcontainer/`, `README.md`
- Existing application code (`config/`, `inventory/`, `manage.py`) is unchanged

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the container image definition and build-context hygiene shared by the compose stack and dev container

- [ ] T001 [P] Create `.dockerignore` at `.dockerignore` to exclude `.git/`, `.venv/`, `__pycache__/`, `*.py[cod]`, `.env`, `.env.*`, `.ruff_cache/`, `.pytest_cache/`, `specs/`, and `.specify/` from the Docker build context (keeps secrets and local artifacts out of the image; data-model.md: Environment Configuration rules)
- [ ] T002 [P] Create the development image definition in `Dockerfile` using `python:3.13-slim`, set `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1`, set workdir `/app`, copy `requirements.txt` and install pinned dependencies before copying source, copy the repository, and set `ENTRYPOINT ["./docker-entrypoint.sh"]` (data-model.md: Application Container.Image definition, Application Container.Base, Application Container.Contents)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core runtime/configuration that MUST be complete before any user story can be validated end-to-end

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T003 [P] Correct `.env.example` in `.env.example` to the variables read by `config/settings.py` with placeholder-only values (`SECRET_KEY`, `DEBUG=True`, `ALLOWED_HOSTS=localhost,127.0.0.1`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT=5433`, `HOST=localhost`) and remove the unused `DB_*` names (data-model.md: Environment Configuration.SECRET_KEY, Environment Configuration.DEBUG, Environment Configuration.ALLOWED_HOSTS, Environment Configuration.POSTGRES_DB, Environment Configuration.POSTGRES_USER, Environment Configuration.POSTGRES_PASSWORD, Environment Configuration.HOST, Environment Configuration.POSTGRES_PORT)
- [ ] T004 [P] Create the startup entrypoint in `docker-entrypoint.sh` (executable) that waits for PostgreSQL with a bounded psycopg retry budget, runs `python manage.py migrate --noinput` after the database is reachable, exits non-zero with a clear message on connection timeout or migration failure, and `exec`s the passed command (data-model.md: Application Container.Entrypoint behavior)

**Checkpoint**: Image inputs, environment template, and startup entrypoint are ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Start the API and Database Together (Priority: P1) 🎯 MVP

**Goal**: A developer can start the application and PostgreSQL together with one command; the app waits for the database, applies migrations automatically, and serves the API on the host.

**Independent Test**: From a clean checkout, run `cp .env.example .env` then `docker compose up --build` and confirm `http://localhost:8000/` responds while the `db` service is healthy and the app uses the PostgreSQL service (see quickstart.md Scenario 1).

### Implementation for User Story 1

- [ ] T005 [US1] Extend `docker-compose.yml` to add top-level `name: inventory-api`, keep the `postgres:17` `db` service and `postgres_data` volume, add a `pg_isready` healthcheck for `db`, and add an `app` service that builds from `Dockerfile` (image `inventory-api`) with `depends_on: db: condition: service_healthy`, `env_file: .env`, environment overrides `HOST=db` and `POSTGRES_PORT=5432`, bind mount `.:/app`, `init: true`, port `8000:8000`, and command `python manage.py runserver 0.0.0.0:8000` (data-model.md: Database Service.Image, Database Service.Service name, Database Service.Internal port, Database Service.Published port, Database Service.Health, Database Service.Storage, Application Container.Command, Application Container.Published port, Application Container.Source mount, Application Container.Signal handling, Environment Configuration.HOST, Environment Configuration.POSTGRES_PORT, Persistent Database Storage.Name, Persistent Database Storage.Mount)
- [ ] T006 [US1] Update `README.md` to add a "Run with Docker" section with the one-command startup flow (`cp .env.example .env`, `docker compose up --build`), the API URL, stop command (`docker compose down`), and a note that the non-containerized local workflow remains supported (contracts/development-environment.md: Command Surface, Port Contract)

**Checkpoint**: User Story 1 is fully functional - `docker compose up --build` brings up db+app, migrates, and serves the API

---

## Phase 4: User Story 2 - Open the Project in a Dev Container (Priority: P2)

**Goal**: A developer can open the repository in a dev container that uses the same image/compose stack, has the runtime, dependencies, and ruff available, and sees host source edits without rebuilding.

**Independent Test**: Open the repository in VS Code with "Reopen in Container", then in the container terminal run `python --version`, `ruff --version`, and `python manage.py check` and confirm they succeed against the `db` service (see quickstart.md Scenario 4).

### Implementation for User Story 2

- [ ] T007 [US2] Create `.devcontainer/devcontainer.json` configuring `dockerComposeFile` `../docker-compose.yml`, `service` `app`, `workspaceFolder` `/app`, forwarded ports `8000` and `5433`, Python/Ruff VS Code extensions, and a lightweight `postCreateCommand` that prints tool versions without overriding the app service command (data-model.md: Dev Container.Compose file, Dev Container.Service, Dev Container.Workspace folder, Dev Container.Forwarded ports, Dev Container.Tooling, Dev Container.Command behavior)
- [ ] T008 [US2] Update `README.md` to add a "Dev container" section documenting the single "Reopen in Container" action, the `/app` workspace, available tooling (`ruff`, `python manage.py`), and that host edits reload without an image rebuild (contracts/development-environment.md: Dev Container Contract, Command Surface)

**Checkpoint**: User Stories 1 AND 2 both work - the stack runs standalone and the same stack opens as a dev container

---

## Phase 5: User Story 3 - Keep Configuration and Data Safe Across Restarts (Priority: P3)

**Goal**: Configuration is environment-driven with placeholder-only committed examples, and database data persists across stop/start/rebuild while resets are explicit.

**Independent Test**: Create data through the app, run `docker compose down` then `docker compose up -d` and confirm data remains; rebuild with `docker compose up -d --build --force-recreate` and confirm data remains; confirm `.env.example` has only placeholders and required variables (see quickstart.md Scenario 3).

### Implementation for User Story 3

- [ ] T009 [US3] Update `README.md` to document environment configuration (`cp .env.example .env`, required variables, container-vs-local `HOST`/`POSTGRES_PORT` values), data persistence across restarts/rebuilds, the destructive reset command `docker compose down -v`, and the rule that real secrets stay in `.env` and are never committed (data-model.md: Environment Configuration.HOST, Environment Configuration.POSTGRES_PORT, Environment Configuration rules, Persistent Database Storage.Name, Persistent Database Storage.Mount, Persistent Database Storage.Lifetime)

**Checkpoint**: User Stories 1, 2, AND 3 work - config is documented/safe and data survives lifecycle operations

---

## Phase 6: User Story 4 - Run Management Tasks Inside the Environment (Priority: P4)

**Goal**: A developer can run management commands (including administrator creation) inside the running environment and knows migrations are applied automatically at startup.

**Independent Test**: On a fresh stack, confirm migrations ran during startup, then run `docker compose exec app python manage.py createsuperuser` and log in at `http://localhost:8000/admin/` (see quickstart.md Scenarios 1 and 2).

### Implementation for User Story 4

- [ ] T010 [US4] Update `README.md` to document running management commands with `docker compose exec app python manage.py <command>`, the administrator-creation step `docker compose exec app python manage.py createsuperuser`, and the note that migrations run automatically on startup and no user is seeded (data-model.md: Administrator Account.Creation, Administrator Account.Rule, Application Container.Entrypoint behavior; contracts/development-environment.md: Command Surface, Failure Contract)

**Checkpoint**: All user stories are independently functional - the environment is startable, editable in a dev container, configurable/persistent, and operable via management commands

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: End-to-end validation and consistency checks across all stories

- [ ] T011 [P] Validate the compose and container files against `specs/004-docker-build/quickstart.md` scenarios and confirm commands/ports match `specs/004-docker-build/contracts/development-environment.md` (no code changes unless a mismatch is found)
- [ ] T012 Run `ruff check .` and `ruff format --check .` from the project environment to confirm the added files introduce no lint/format regressions in tracked Python/config files

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational - delivers the MVP runnable stack
- **User Story 2 (Phase 4)**: Depends on User Story 1 (`docker-compose.yml` and `app` service must exist)
- **User Story 3 (Phase 5)**: Depends on User Story 1; documentation content references the stack and `.env.example` from Foundational
- **User Story 4 (Phase 6)**: Depends on User Story 1 (running app container required for `docker compose exec`)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - no dependencies on other stories
- **User Story 2 (P2)**: Depends on US1's compose/app service; independently testable once US1 is running
- **User Story 3 (P3)**: Depends on US1's running stack for persistence validation; configuration/template groundwork is already in Foundational
- **User Story 4 (P4)**: Depends on US1's running stack for management commands; independently testable once US1 is running

### Within Each User Story

- Compose/runtime implementation before README documentation for that story
- Story checkpoint validates the story independently
- README updates touch the same file (`README.md`) and MUST be completed in story priority order (T006 → T008 → T009 → T010), not in parallel

### Parallel Opportunities

- T001 and T002 can run in parallel (different files: `.dockerignore` and `Dockerfile`)
- T003 and T004 can run in parallel after Setup (different files: `.env.example` and `docker-entrypoint.sh`)
- T011 can run in parallel with T012 during Polish (validation review vs lint command), after story work is complete
- User Stories 2, 3, and 4 can be worked in parallel after US1 completes, except their `README.md` edits which must be sequenced

---

## Parallel Example: Setup

```bash
Task: "T001 [P] Create .dockerignore in .dockerignore"
Task: "T002 [P] Create Dockerfile in Dockerfile"
```

## Parallel Example: Foundational

```bash
Task: "T003 Correct .env.example in .env.example"
Task: "T004 Create docker-entrypoint.sh in docker-entrypoint.sh"
```

## Parallel Example: After User Story 1

```bash
# US2 can start once T005 is done:
Task: "T007 [US2] Create .devcontainer/devcontainer.json in .devcontainer/devcontainer.json"

# US3/US4 documentation can be prepared, but README.md edits must be applied sequentially:
Task: "T008 [US2] Update README.md (then T009, then T010)"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: run `cp .env.example .env && docker compose up --build` and confirm the API responds
5. Demo/review the runnable stack

### Incremental Delivery

1. Setup + Foundational → image, env template, and entrypoint ready
2. Add User Story 1 → validate startup/migration/API → MVP
3. Add User Story 2 → validate dev container open + tooling
4. Add User Story 3 → validate config safety + persistence/reset
5. Add User Story 4 → validate management commands + admin creation
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once User Story 1 is done:
   - Developer A: User Story 2 (`.devcontainer/devcontainer.json`)
   - Developer B: User Story 3 (README config/persistence section, after US2 README edit if overlapping)
   - Developer C: User Story 4 (README management/admin section, sequenced after other README edits)
3. Stories complete and integrate independently; README same-file edits are sequenced

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- No automated tests were generated because tests are not requested and the constitution places them out of scope
- No application code, migration, serializer, or API contract changes are required; `config/settings.py`, `manage.py`, and `inventory/` remain unchanged
- `data-model.md` is the canonical source for configuration/runtime constraints; task descriptions cite `data-model.md` `Entity.field` entries rather than duplicating full constraint prose
- Commit after each task or logical group
- Stop at any checkpoint to validate the story independently
