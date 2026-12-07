# Research: Containerized Development Environment

This document resolves every design choice for the feature. The specification contains no open `NEEDS CLARIFICATION` items. Each decision records the chosen approach, its rationale, and the alternatives that were rejected.

## Runtime and Base Image

- **Decision**: Build the application image from the official `python:3.13-slim` image and install the pinned `requirements.txt` with pip. Do not add system packages.
- **Rationale**: The project targets Python 3.13 and its venv runs 3.13.5. `psycopg-binary` supplies a bundled libpq, so no compiler or `libpq-dev` build dependencies are needed on slim. No extra OS packages keeps the image small and avoids adding anything that resembles a new dependency.
- **Alternatives considered**: `python:3.13-alpine` (musl wheels and a different libc add avoidable risk), `python:3.13` full image (much larger, no benefit here), and multi-stage production hardening (explicitly out of scope per the spec).

## Image Build and Layer Caching

- **Decision**: In the `Dockerfile`, copy `requirements.txt` and run `pip install` before copying the rest of the source. Set `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1`. Provide a `.dockerignore` that excludes `.git`, `.venv`, `__pycache__`, `*.py[cod]`, `.env*`, caches, and `specs/`/`.specify/`.
- **Rationale**: Dependency installation then remains cached when only source changes, satisfying FR-017 and SC-008. The ignore file keeps the build context small and prevents `.env` and the virtualenv from entering the image.
- **Alternatives considered**: Copying everything first (invalidates the dependency layer on every edit), and installing into a virtualenv inside the image (redundant for a single-purpose container).

## Database Readiness and Startup Ordering

- **Decision**: Add a `healthcheck` to the `db` service using `pg_isready`, and declare `depends_on: db: {condition: service_healthy}` on the `app` service. Additionally, the entrypoint retries a `psycopg` connection with a bounded attempt budget before proceeding.
- **Rationale**: Compose's `depends_on` with `condition: service_healthy` prevents the common startup race, and the bounded entrypoint retry covers the remaining gap between "healthy" and "accepting this connection." Using `psycopg` (already installed) avoids adding `postgresql-client` or a wait script dependency. A bounded budget ensures a genuinely broken database fails loudly instead of hanging forever (FR-006, edge cases, SC-007).
- **Alternatives considered**: `depends_on` alone (waits only for container start, not readiness), a `wait-for-it.sh`/`wait-for` dependency (new dependency), installing `postgresql-client` just for `pg_isready` in the app image (extra OS package), and retrying `migrate` directly (would mask real migration errors as "database not ready").

## Automatic Migrations

- **Decision**: The entrypoint runs `python manage.py migrate --noinput` after the database is reachable and before `exec`-ing the service command. A failed migration aborts startup with a non-zero exit code.
- **Rationale**: This is the clarification (Session 2026-12-06) and FR-015: a fresh `docker compose up` yields a schema-ready API without a manual step, and the API never serves on an unprepared schema. `migrate` is idempotent, so repeated starts are safe.
- **Alternatives considered**: A documented manual `migrate` step (rejected by the clarification; breaks FR-016/SC-001) and a flag-gated migration (extra configuration surface for no benefit in this dev-only environment).

## Configuration Split (local vs container)

- **Decision**: Keep a single `.env` file for secrets and local values. Compose reads it for interpolation (the `db` service uses `${POSTGRES_*}`) and passes it to the app via `env_file`, then overrides only the network-dependent values with `environment: HOST: db` and `POSTGRES_PORT: 5432`. The local (non-container) workflow keeps `HOST=localhost` and `POSTGRES_PORT=5433`. This is safe because `django-environ`'s `read_env` does not overwrite variables already present in the process environment, and Compose's `environment` block takes precedence over `env_file`.
- **Rationale**: The app must reach the database by service name inside the compose network while host tooling uses the published port; expressing that as a small compose override avoids maintaining two divergent env files and keeps secrets in one gitignored place. FR-004/FR-005 are satisfied, and the host-side workflow in FR-019 still works.
- **Alternatives considered**: Two env files (`.env` and `.env.docker`) — more to document and keep in sync; putting `HOST=db` into `.env` — breaks the host workflow; changing `config/settings.py` to derive the host from a container flag — unnecessary application-code change.

## Example Environment File

- **Decision**: Rewrite `.env.example` to the variables the settings actually read: `SECRET_KEY`, `DEBUG=True`, `ALLOWED_HOSTS=localhost,127.0.0.1`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT=5433`, `HOST=localhost`, all with placeholder values.
- **Rationale**: The current example uses `DB_*` names that `config/settings.py` never reads, so copying it produces a broken configuration. Aligning the example with the code satisfies FR-010 and removes a first-run failure; `DEBUG=True` and the host mapping make the local and container flows work from one template.
- **Alternatives considered**: Renaming settings to the `DB_*` names (touches application code and diverges from the compose variable names already in use) and shipping separate examples per workflow (duplication).

## Compose Topology and Naming

- **Decision**: Add a top-level `name: inventory-api`, an `app` service built from the repository `Dockerfile` with image name `inventory-api`, `ports: "8000:8000"`, `env_file: .env`, the env overrides above, a source bind mount `.:/app`, and `init: true`. Keep the existing `db` service (`postgres:17`, host port `5433:5432`) and add its healthcheck.
- **Rationale**: Matches the naming chosen in the spec assumptions, keeps the existing database service intact as required, and publishes the API on the assumed port. `init: true` gives clean signal handling for the dev server. The source bind mount provides live reload for the compose-run server as well as the dev container (FR-013).
- **Alternatives considered**: A separate `dev` service (duplicate service and port mapping for little gain), replacing the compose file (spec says extend it), and not publishing the database port (host tooling and the local workflow need `5433`).

## Data Persistence

- **Decision**: Keep the existing named volume `postgres_data` mounted at `/var/lib/postgresql` for the `db` service.
- **Rationale**: The volume already persists the `data` directory beneath the mount, so data survives `stop`, `start`, `down` (without `-v`), and image rebuilds, satisfying FR-008/SC-003. Keeping the current mount avoids orphaning an existing developer volume.
- **Alternatives considered**: Remounting at `/var/lib/postgresql/data` (more conventional, but would strand any existing volume data for a dev environment) and bind-mounting a host directory (less portable, permission friction across platforms).

## Dev Container

- **Decision**: Add `.devcontainer/devcontainer.json` with `dockerComposeFile: ["../docker-compose.yml"]`, `service: "app"`, `workspaceFolder: "/app"`, `forwardPorts: [8000, 5433]`, VS Code Python/ruff extensions, and a lightweight `postCreateCommand` that prints tool versions. Do not override the service command, so opening the dev container starts the same stack (database + app) and the app server.
- **Rationale**: Reusing the compose stack and `app` service means the dev container is the exact application runtime (FR-011) with dependencies and ruff already present (FR-012), and the bind mount makes host edits visible without rebuilds (FR-013). Letting the normal command run keeps one documented path for both `docker compose up` and "open in container" (FR-016).
- **Alternatives considered**: A Dockerfile-only dev container (diverges from the compose stack), `overrideCommand: true` plus a manual `runserver` (an extra step and a second definition of how to start the app), and a separate dev-specific image stage (more complexity than this dev-only environment needs).

## Live Reload

- **Decision**: Mount the repository at `/app` in the `app` service and run `python manage.py runserver 0.0.0.0:8000` as the default command.
- **Rationale**: Django's autoreloader picks up host edits through the bind mount. Binding to `0.0.0.0` is required for the container port to be reachable from the host. This satisfies Story 2's live-edit scenario.
- **Alternatives considered**: Copying code only (no live reload), and `gunicorn`/`uvicorn` (production servers, out of scope).

## Administrator Creation

- **Decision**: Do not seed any user. Document `docker compose exec app python manage.py createsuperuser` (or the equivalent inside the dev container terminal) in the README/quickstart.
- **Rationale**: This is the clarification (Session 2026-12-06) and FR-020. It avoids committing default credentials or auto-creating accounts, while giving developers a clear path to authenticated use.
- **Alternatives considered**: A fixed `admin`/`admin` dev account (credential leakage risk) and env-driven auto-creation (extra startup logic and configuration).

## Platform and Architecture

- **Decision**: Do not pin `platform:` in compose. Rely on the multi-arch `python:3.13-slim` and `postgres:17` images and on `psycopg-binary`, which publishes x86_64 and aarch64 manylinux wheels.
- **Rationale**: The same stack then runs on Intel/AMD and Apple Silicon without per-machine changes, satisfying FR-018/SC-006.
- **Alternatives considered**: Pinning `linux/amd64` (slow emulation on Apple Silicon) and per-architecture compose overrides (unnecessary given available wheels).

## Secrets and Repository Hygiene

- **Decision**: `.env` remains gitignored and is excluded from the Docker build context. `.env.example` contains only placeholders. No secrets are passed as build `ARG`s or committed to the image.
- **Rationale**: Satisfies FR-009/SC-005. Runtime `env_file`/`environment` injection keeps values out of image layers.
- **Alternatives considered**: Baking a `.env` into the image (leaks secrets into layers) and using build args (still leak into image metadata).

## Preserving the Existing Workflow

- **Decision**: Leave `config/settings.py`, `manage.py`, and the application code untouched; the existing `venv + pip + manage.py` workflow continues to read `.env`. Document both workflows side by side.
- **Rationale**: FR-019 requires the non-containerized path to remain usable, and the constitution favors the smallest change.
- **Alternatives considered**: Making containers the only supported path (breaks FR-019) and refactoring settings to require container-only variables (unnecessary application change).

## Documentation

- **Decision**: Update `README.md` with three short sections: start the stack with one command, open the dev container, and create an administrator. Keep the existing local setup section.
- **Rationale**: FR-016 and FR-020 require the start and admin-creation steps to be documented; the README is the existing entry point for developers.
- **Alternatives considered**: Relying only on `specs/` docs (not where developers look) and adding a separate long guide (duplication).
