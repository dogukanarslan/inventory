# Quickstart: Containerized Development Environment

Manual validation guide for this feature. See [contracts/development-environment.md](contracts/development-environment.md) for the environment contract and [data-model.md](data-model.md) for runtime entities. No automated test suite is added, per the project constitution.

## Prerequisites

- Docker Desktop or Docker Engine with Compose v2 (`docker compose version` works)
- Ports `8000` and `5433` free on the host
- Optional: VS Code with the Dev Containers extension for the dev container flow
- No host Python installation is required for the container flow

## Setup

```bash
cp .env.example .env
```

Leave the placeholder values as-is for a first run, or edit `POSTGRES_*`/`SECRET_KEY`. For local (non-container) work, the values in `.env` already point at `localhost:5433`; the compose `app` service overrides them to `db:5432` at runtime.

## Scenario 1 — One command to a running API (Story 1)

```bash
docker compose up --build
```

Expected:

- `db` becomes healthy (the healthcheck passes).
- `app` logs a database-wait line, then `Applying database migrations...`, then the Django development server starts.
- No manual `migrate` step is needed.
- The API answers on `http://localhost:8000`.

Verify from another terminal:

```bash
curl -i http://localhost:8000/inventory/
```

Expected: an authentication rejection (the API requires login), proving the app is up and routing requests. Open `http://localhost:8000/admin/` and confirm the login page renders.

Stop the stack (data preserved):

```bash
docker compose down
```

## Scenario 2 — Create an administrator (Clarification: no seeding)

```bash
docker compose up -d
docker compose exec app python manage.py createsuperuser
```

Follow the prompts, then log in at `http://localhost:8000/admin/`. Confirm no user exists before you create one (a fresh stack has none) and that you can reach authenticated pages afterward.

## Scenario 3 — Data survives stop, restart, and rebuild (Story 3)

1. While logged into the admin, add a Product (or an Inventory).
2. `docker compose down`
3. `docker compose up -d`
4. Reload the admin and confirm the record is still present.
5. Rebuild and recreate:

   ```bash
   docker compose up -d --build --force-recreate
   ```

6. Confirm the record is still present.

Destructive reset (only when you intend to wipe data):

```bash
docker compose down -v
```

## Scenario 4 — Open the dev container (Story 2)

1. Open the repository in VS Code and choose **Reopen in Container** (or the equivalent "Open Folder in Container" action).
2. Expected: the stack starts from `docker-compose.yml`; the workspace is `/app`; the app server is running.
3. In the container terminal:

   ```bash
   python --version
   ruff --version
   python manage.py check
   ```

   Expected: Python 3.13, ruff, and a clean Django check. No host installation was needed.
4. Edit a Python or template file on the host (or in the container) and confirm the running server reloads without rebuilding the image.
5. Run a management command in the container terminal:

   ```bash
   python manage.py createsuperuser
   ```

## Scenario 5 — Database readiness and failure handling (Edge cases)

- **Slow database**: start the stack and confirm `app` retries the connection instead of exiting while `db` is still starting.
- **Wrong credentials**: change `POSTGRES_PASSWORD` in `.env` for the `app` only (or use an invalid value) and confirm `app` exits non-zero with a clear database error rather than serving.
- **Failed migration**: introduce a temporary broken migration locally and confirm `app` exits non-zero and does not serve; remove it afterward.
- **Missing setting**: remove `SECRET_KEY` from `.env` and confirm startup fails with a message naming the missing setting.
- **Port conflict**: occupy `8000` (e.g. with another server) and confirm Compose reports the bind error and does not start a partial stack.

## Scenario 6 — Existing local workflow still works (Story 3 / FR-019)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d db
python manage.py migrate
python manage.py runserver
```

Expected: the non-containerized workflow still runs against the published `db` port (`localhost:5433`) using the same `.env`.

## Scenario 7 — Image rebuild reuses dependency layers (SC-008)

Change only an application source file, then:

```bash
docker compose build app
```

Expected: the `pip install` layer is reused (no full dependency re-download); only the source-copy layer and later steps rebuild.

## Notes

- The named volume `postgres_data` is removed only by `docker compose down -v`.
- The stack targets `linux/amd64` and `linux/arm64`; no `platform:` pin is used.
- Real secrets must stay in `.env`; never commit them or bake them into the image.
