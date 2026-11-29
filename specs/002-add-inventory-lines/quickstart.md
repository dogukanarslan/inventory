# Quickstart: Inventory Lines

Manual verification guide for the feature. See [contracts/inventory-lines.md](contracts/inventory-lines.md) for endpoint details and [data-model.md](data-model.md) for field rules. No automated test suite is added, per the project constitution.

## Prerequisites

- Python 3.13+ and PostgreSQL available locally
- Create and configure `.env` from `.env.example` (database settings and `SECRET_KEY`)
- Two user accounts to verify ownership isolation

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Log in at `/api-auth/login/` with the first user before using the browsable API.

## Validation Scenarios

1. **Create an inventory** — POST `/inventory/` with a `title` and optional `description`. Expected: 201 and the new inventory `id`.
2. **Add a line** — POST `/inventory/{id}/lines/` with `name`, `description`, `price`, and `slots` (for example, `24.99` and `2`). Expected: 201 and all four details in the response.
3. **See lines in the inventory** — GET `/inventory/{id}/`. Expected: the `lines` array includes the new line with all four details.
4. **List and retrieve lines** — GET `/inventory/{id}/lines/` and GET `/inventory/{id}/lines/{line_id}/`. Expected: 200 with the same line details.
5. **Update a line** — PATCH `/inventory/{id}/lines/{line_id}/` with a new `price` and `slots`. Expected: 200 and the changed values appear when the inventory is viewed again.
6. **Remove a line** — DELETE `/inventory/{id}/lines/{line_id}/`. Expected: 204, the line no longer appears in the inventory, and the inventory remains.
7. **Reject invalid input** — Try a missing/whitespace `name`, a duplicate `name` in the same inventory, a negative `price`, a price with three decimals, and `slots` of 0 or 1.5. Expected: 400 with a clear field-specific message and no stored change.
8. **Enforce ownership** — With a second user, GET or modify the first user's line URL. Expected: 404 in every case.
9. **Require authentication** — Make the same request while logged out. Expected: authentication rejection.
10. **Delete the inventory** — DELETE `/inventory/{id}/`. Expected: 204, and the former line URL now returns 404 for the owner.

## Notes

- Formatting and linting: `ruff format` and `ruff check`.
- The migration for the new model must be generated with `python manage.py makemigrations inventory` and reviewed before applying; do not edit existing migrations.
- Manual spot-check that line list/detail responses feel immediate under normal local use; no numeric performance target is defined.
