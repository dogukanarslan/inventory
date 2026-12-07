# Data Model: Containerized Development Environment

This feature introduces **no database schema changes**. The existing `Inventory`, `Product`, and `InventoryLine` models and their migrations are untouched. The "entities" below are the runtime and configuration elements of the development environment; they are documented so implementation and validation have a shared vocabulary.

## Entity: Application Container

The running instance of the project built from the repository image definition.

- **Image definition**: `Dockerfile` at the repository root.
- **Base**: `python:3.13-slim`.
- **Contents**: pinned dependencies from `requirements.txt`, project source at `/app`, `docker-entrypoint.sh`.
- **Command**: `python manage.py runserver 0.0.0.0:8000` (default; live reload enabled).
- **Entrypoint behavior**: wait for the database within a bounded retry budget → run `python manage.py migrate --noinput` → `exec` the command.
- **Published port**: host `8000` → container `8000`.
- **Source mount**: repository mounted at `/app` for live edits.
- **Signal handling**: enabled (`init: true` in compose).

**Constraints**:
- Must connect to the database by service name, never a host-only address (FR-004/FR-005).
- Must not start serving if migrations fail (FR-015).
- Must not contain real secrets (FR-009).

## Entity: Database Service

The PostgreSQL service in the compose stack.

- **Image**: `postgres:17`.
- **Service name**: `db` (the network hostname used by the application).
- **Internal port**: `5432`.
- **Published port**: host `5433` → container `5432`.
- **Credentials**: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` from the environment.
- **Health**: `pg_isready` healthcheck; the application waits for `service_healthy`.
- **Storage**: named volume `postgres_data` at `/var/lib/postgresql`.

**Constraints**:
- Must be reachable by the app as `db:5432` inside the compose network (FR-004).
- Data must persist across restarts and rebuilds (FR-008).

## Entity: Environment Configuration

The set of values supplied through `.env`/environment.

| Variable | Purpose | Container value | Local value |
|----------|---------|-----------------|-------------|
| `SECRET_KEY` | Django secret key | from `.env` | from `.env` |
| `DEBUG` | Debug flag | from `.env` (`True` for dev) | from `.env` |
| `ALLOWED_HOSTS` | Allowed host headers | `localhost,127.0.0.1` | `localhost,127.0.0.1` |
| `POSTGRES_DB` | Database name | from `.env` | from `.env` |
| `POSTGRES_USER` | Database user | from `.env` | from `.env` |
| `POSTGRES_PASSWORD` | Database password | from `.env` | from `.env` |
| `HOST` | Database host | `db` (compose override) | `localhost` |
| `POSTGRES_PORT` | Database port | `5432` (compose override) | `5433` |

**Rules**:
- `.env` is gitignored and excluded from the build context; `.env.example` contains placeholders only.
- Compose `environment` overrides `env_file` for `HOST` and `POSTGRES_PORT`; `django-environ` does not overwrite already-set process variables, so the container and host values do not leak into each other.
- Every required setting is documented in `.env.example` (FR-010).

## Entity: Dev Container

The developer workspace defined by `.devcontainer/devcontainer.json`.

- **Compose file**: `../docker-compose.yml`.
- **Service**: `app`.
- **Workspace folder**: `/app`.
- **Forwarded ports**: `8000` (API), `5433` (database for host tools).
- **Tooling**: Python runtime, pinned dependencies, `ruff`.
- **Command behavior**: inherits the app service command, so opening the container starts the stack and the server.

**Constraints**:
- Built from the same image definition as the application (FR-011).
- Host source edits are visible without an image rebuild (FR-013).
- Management commands run inside the environment (FR-014).

## Entity: Persistent Database Storage

- **Name**: `postgres_data` (named compose volume).
- **Mount**: `/var/lib/postgresql` on the `db` service.
- **Lifetime**: independent of `app` container recreation and image rebuilds; removed only by an explicit `docker compose down -v`.

## Entity: Administrator Account

- **Source**: existing Django authentication (`auth_user`), created manually.
- **Creation**: `docker compose exec app python manage.py createsuperuser` (or the equivalent terminal in the dev container).
- **Rule**: never created automatically and never seeded with committed credentials (FR-020).

## Relationships

```text
Environment Configuration ──feeds──> Application Container
Environment Configuration ──feeds──> Database Service
Application Container ──depends_on / connects to──> Database Service (db:5432)
Application Container ──publishes──> host :8000
Database Service ──publishes──> host :5433
Database Service ──stores data in──> Persistent Database Storage
Dev Container ──reuses──> Application Container image + Database Service
Administrator Account ──created via──> Application Container management command
```

## State / Lifecycle Notes

- **Startup**: `db` starts → healthcheck passes → `app` starts → retry connection → migrate → serve.
- **Migration failure**: `app` exits non-zero; the API is not served.
- **Stop / restart**: containers stop; `postgres_data` persists.
- **Rebuild**: `app` image is rebuilt; `postgres_data` persists.
- **Reset**: `docker compose down -v` removes the volume and all data (documented as destructive).
