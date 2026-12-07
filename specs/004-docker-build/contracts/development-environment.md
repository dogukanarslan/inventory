# Contract: Development Environment

This feature exposes a developer-facing interface rather than a network API. The contract covers the compose services, ports, environment variables, commands, and dev container behavior that users and tooling can rely on.

## 1. Compose Services

Compose project name: `inventory-api`. File: `docker-compose.yml`.

### `db` (PostgreSQL)

| Property | Contract |
|----------|----------|
| Image | `postgres:17` |
| Network hostname | `db` |
| Internal port | `5432` |
| Published port | `5433` (host) |
| Volume | `postgres_data:/var/lib/postgresql` |
| Required env | `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` |
| Healthcheck | `pg_isready` against the configured user/database; interval ~3s, tolerant retries |

### `app` (Django)

| Property | Contract |
|----------|----------|
| Build | `.` (repository root `Dockerfile`) |
| Image | `inventory-api` |
| Depends on | `db` with `condition: service_healthy` |
| Published port | `8000` (host) → `8000` (container) |
| Env | `env_file: .env`, overridden by `HOST=db`, `POSTGRES_PORT=5432` |
| Volume | `.:/app` (source, for live reload) |
| Init | `true` (signal handling) |
| Default command | `python manage.py runserver 0.0.0.0:8000` |
| Entrypoint | wait for DB → `python manage.py migrate --noinput` → `exec "$@"` |

## 2. Port Contract

| Port | Used for | Reachable from |
|------|----------|----------------|
| `8000` | Django API / admin / browsable API | Host browser and container network |
| `5433` | PostgreSQL (host mapping of `5432`) | Host tools (psql, GUI clients) |
| `5432` | PostgreSQL inside the compose network | `app` container only |

## 3. Environment Variable Contract

All values come from `.env` (gitignored) or the process environment. Placeholders live in `.env.example`.

| Variable | Required | Notes |
|----------|----------|-------|
| `SECRET_KEY` | Yes | Non-empty; never commit a real value |
| `DEBUG` | Yes | `True` for development |
| `ALLOWED_HOSTS` | Yes | Comma-separated; include `localhost,127.0.0.1` |
| `POSTGRES_DB` | Yes | Database name; also used by `db` init |
| `POSTGRES_USER` | Yes | Database user; also used by `db` init |
| `POSTGRES_PASSWORD` | Yes | Database password; also used by `db` init |
| `HOST` | Yes | `db` in containers, `localhost` on the host |
| `POSTGRES_PORT` | Yes | `5432` in containers, `5433` on the host |

**Precedence**: compose `environment` > `env_file` > `.env` values read by `django-environ` (which does not overwrite already-set process variables).

**Example `.env.example`** (placeholders only):

```dotenv
SECRET_KEY=change-me
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
POSTGRES_DB=inventory
POSTGRES_USER=inventory
POSTGRES_PASSWORD=inventory
POSTGRES_PORT=5433
HOST=localhost
```

## 4. Command Surface

| Command | Expected outcome |
|---------|------------------|
| `cp .env.example .env` | Creates local configuration from placeholders |
| `docker compose up --build` | Builds `app`, starts `db` + `app`, waits for DB, migrates, serves on `http://localhost:8000` |
| `docker compose down` | Stops containers; preserves `postgres_data` |
| `docker compose down -v` | Stops containers **and deletes** database data |
| `docker compose exec app python manage.py createsuperuser` | Creates an administrator interactively |
| `docker compose exec app python manage.py <command>` | Runs any management command in the app environment |
| `docker compose exec app ruff check` / `ruff format` | Lints / formats inside the environment |
| Open folder in dev container | Starts `db` + `app` from `docker-compose.yml`, attaches at `/app`, server running |

## 5. Dev Container Contract

File: `.devcontainer/devcontainer.json`.

| Property | Contract |
|----------|----------|
| `dockerComposeFile` | `["../docker-compose.yml"]` |
| `service` | `app` |
| `workspaceFolder` | `/app` |
| `forwardPorts` | `[8000, 5433]` |
| Tooling | Python 3.13, pinned deps, `ruff` |
| Command | Inherits the app service command (server runs on open) |

## 6. Failure Contract

| Condition | Expected behavior |
|-----------|-------------------|
| Database not yet ready | Entrypoint retries; no crash while within the retry budget |
| Database unreachable after the budget | Non-zero exit with a clear message; API not served |
| Migration failure | Non-zero exit with the migration error; API not served |
| Missing/empty required setting | Startup fails with a message naming the missing variable |
| Port already in use | Compose reports the bind error; stack does not start partially |
| Fresh environment, no users | API enforces authentication; developer creates an administrator via the documented command |

## 7. Explicit Non-Contract

- No production server, TLS, reverse proxy, or multi-replica behavior.
- No automatic user or sample-data seeding.
- No new API endpoints or changes to existing request/response payloads.
- No changes to database schema or migrations.
