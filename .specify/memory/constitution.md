# Inventory Management API Constitution

## Core Principles

### I. Simplicity First
Build the simplest thing that works. Do not add abstractions, layers, or features for needs that do not exist yet (YAGNI). Prefer Django and DRF built-ins over custom code.

### II. Thin Views, Logic in Services
Views and serializers handle request/response and validation only. Business logic lives in models or in a `services.py` module per app. Views never contain business rules.

### III. Stable API Contract
DRF serializers define the API contract. Errors use a consistent format. Avoid breaking changes to existing endpoints where possible. The API is not versioned for now.

### IV. Customer Data Isolation
Every endpoint requires authentication by default. Customers can only read and modify their own inventories. Querysets are always scoped to the requesting user, and permissions are enforced on every endpoint.

### V. Safe Migrations
Never edit a migration that has been applied or committed. Migrations must be generated through Django and reviewed before committing. Avoid destructive changes (dropping columns or tables) without an explicit plan.

## Technical Constraints

- Python and Django
- Database: PostgreSQL
- API framework: Django REST Framework
- No new dependencies without discussion
- Secrets and configuration come from environment variables, never from committed code
- The inventory model should stay extensible, since connected inventory items are planned for the future
- Automated tests are out of scope for now and may be introduced later

## Development Workflow

- Format and lint with ruff (`ruff format`, `ruff check`)
- Keep changes small and focused on one feature or fix
- Type hints are encouraged but optional

## Governance

No formal governance rules.

**Version**: 1.0.0 | **Ratified**: 2026-11-28 | **Last Amended**: 2026-11-28