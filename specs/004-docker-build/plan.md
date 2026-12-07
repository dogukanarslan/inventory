# Implementation Plan: Containerized Development Environment

**Branch**: `004-docker-build` | **Date**: 2026-12-06 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/004-docker-build/spec.md`

## Summary

Add a development-oriented container environment for the existing Django/DRF inventory API: one image definition, an entrypoint that waits for PostgreSQL and applies migrations, and an extended compose stack that runs the application and database together. Provide a dev container configuration built from the same image and stack, keep all configuration environment-driven, persist database data in a named volume, and correct the example environment file so it matches what the application actually reads. No database schema, API, or application-code changes are introduced.

## Technical Context

**Language/Version**: Python 3.13 (project venv is 3.13.5); Docker Compose v2; POSIX `sh` for the entrypoint

**Primary Dependencies**: Django 6.1.3, djangorestframework 3.18.3, django-environ 0.14.0, psycopg 3.3.9 + psycopg-binary 3.3.9, ruff 0.17.6; base image `python:3.13-slim`; database image `postgres:17`

**Storage**: PostgreSQL 17 from the compose `db` service, persisted in the named volume `postgres_data`; no new application tables

**Testing**: No automated tests (project constitution places automated tests out of scope); manual validation via [quickstart.md](./quickstart.md)

**Target Platform**: Linux containers on Docker Desktop or Docker Engine; `linux/amd64` and `linux/arm64`; VS Code Dev Containers (open `devcontainer.json` conventions)

**Project Type**: Single-project web service (existing Django app at the repository root)

**Performance Goals**: Clean start → responding API within 90 seconds; clean checkout → running API in ≤3 commands and <10 minutes

**Constraints**: Development-only single-stage image (no production hardening); no new Python dependencies; secrets only via `.env`/environment, never committed or baked into the image; existing non-containerized workflow must keep working; single developer workstation scope (one app + one database container)

**Scale/Scope**: One local developer environment; two services (`app`, `db`); no horizontal scaling or multi-replica concerns

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate | Result |
|-----------|------|--------|
| I. Simplicity First | Use the smallest set of artifacts: one Dockerfile, one entrypoint, one compose file, one dev container file. No orchestrators, reverse proxies, or extra services. | PASS |
| II. Thin Views, Logic in Services | Infrastructure only; no view/serializer/business-logic changes. | PASS |
| III. Stable API Contract | No API endpoints, serializers, or payloads change. | PASS |
| IV. Customer Data Isolation | Authentication/permission behavior is unchanged; the container only changes how the app reaches its database. | PASS |
| V. Safe Migrations | Migrations are applied by Django's `migrate` command at startup; no migration files are edited. Startup fails rather than serving on a failed migration. | PASS |
| Technical Constraint: no new dependencies without discussion | No new Python runtime dependencies; the wait loop reuses the already-pinned `psycopg`. | PASS |
| Technical Constraint: secrets from environment | Configuration comes from `.env`/environment; `.env` stays gitignored and out of the build context. | PASS |
| Technical Constraint: PostgreSQL | The existing `postgres:17` service is reused. | PASS |
| Technical Constraint: tests out of scope | No test framework added; validation is manual. | PASS |
| Development Workflow: ruff | ruff 0.17.6 is already pinned and installed in the image; dev container exposes it. | PASS |

**Post-Phase 1 re-check**: The design adds only container/dev-container files, a `.dockerignore`, and an entrypoint shell script; it introduces no schema, dependency, or API changes. All gates still PASS. Complexity Tracking is empty.

## Project Structure

### Documentation (this feature)

```text
specs/004-docker-build/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   └── development-environment.md
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
.
├── Dockerfile                     # Application image (python:3.13-slim, dev-oriented)
├── docker-entrypoint.sh           # Wait for DB → migrate → exec the service command
├── .dockerignore                  # Keep .venv, .env, caches, specs out of the build context
├── docker-compose.yml             # Extend: add `app`, add db healthcheck (keep `db` + volume)
├── .env.example                   # Corrected to the POSTGRES_*/HOST vars the settings read
├── .devcontainer/
│   └── devcontainer.json          # Dev container: same compose stack, `app` service, /app workspace
├── manage.py
├── requirements.txt
├── pyproject.toml
├── README.md                      # Document one-command start, admin creation, dev container
├── config/
│   ├── settings.py                # Unchanged (reads env; no code edits)
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── inventory/                     # Unchanged application code and migrations
```

**Structure Decision**: The project is a single Django web service rooted at the repository. Container assets are added at the repository root (`Dockerfile`, `docker-entrypoint.sh`, `.dockerignore`, `docker-compose.yml`) and dev container settings in `.devcontainer/`. The existing `db` service and `postgres_data` volume are kept and extended rather than replaced. No new app or source package is created.

## Complexity Tracking

> No constitution violations; this section is intentionally empty.
