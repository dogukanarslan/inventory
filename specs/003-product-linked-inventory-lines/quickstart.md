# Quickstart: Products Linked to Inventory Lines

Manual verification guide for the feature. See [contracts/products.md](contracts/products.md) and [contracts/inventory-lines.md](contracts/inventory-lines.md) for endpoint details and [data-model.md](data-model.md) for field rules. No automated test suite is added, per the project constitution.

## Prerequisites

- Python 3.13+ and PostgreSQL available locally
- Create and configure `.env` from `.env.example` (database settings and `SECRET_KEY`)
- A staff/superuser account for admin maintenance and at least two customer accounts to verify ownership isolation

## Destructive Migration Warning

The feature migration deletes every pre-existing inventory line, as approved by the spec. Do not apply it to a database whose line data must be preserved.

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

Log in at `/api-auth/login/` as a customer before using the browsable API, and at `/admin/` as the staff user for catalog maintenance. Create a second customer through the admin site.

## Validation Scenarios

### Catalog

1. **Add a product** — In `/admin/`, add a Product with a name, optional description, price (for example `24.99`), and 2 slots. Expected: the product saves and appears in the admin product list.
2. **List and retrieve the catalog** — As a customer, GET `/products/` and GET `/products/{id}/`. Expected: 200 with the product's name, description, price, slots, and timestamps.
3. **Reject customer catalog writes** — While logged in as a non-staff customer, POST, PUT, PATCH, and DELETE `/products/` and `/products/{id}/`. Expected: 405 in every case and no catalog change.
4. **Require authentication for the catalog** — Request `/products/` while logged out. Expected: authentication rejection.
5. **Validate product fields** — In admin, try a blank/whitespace name, a name over 100 characters, a negative price, a price with three decimals, and slots of 0 or 1.5. Expected: form errors and nothing stored. A price of 0 and two products with the same name are accepted.

### Inventory Lines

6. **Create an inventory** — As the first customer, POST `/inventory/` with a title and optional description. Expected: 201 and the new inventory `id`.
7. **Add a line referencing a product** — POST `/inventory/{inventory_id}/lines/` with `{"product_id": <id>}`. Expected: 201 with the line's `id`, nested `product` details, and timestamps.
8. **View the inventory with product details** — GET `/inventory/{inventory_id}/`. Expected: 200 and each entry in `lines` shows its product's name, description, price, and slot count without extra requests.
9. **List and retrieve lines** — GET `/inventory/{inventory_id}/lines/` and GET `/inventory/{inventory_id}/lines/{line_id}/`. Expected: 200 with the same nested product details.
10. **Allow duplicate product lines** — Add a second line to the same inventory with the same `product_id`. Expected: 201; both lines exist and neither stores a quantity.
11. **Reflect product changes immediately** — In admin, change the product's name, description, price, and slots. Reload the inventory and line URLs. Expected: every referencing line shows the new values.
12. **Reject an unknown product** — POST a line with a `product_id` that does not exist. Expected: 400 with a `product_id` field error and no line created.
13. **Reject line changes** — Send PUT or PATCH to `/inventory/{inventory_id}/lines/{line_id}/`. Expected: 405 and no change. To use another product, DELETE the line and POST a new one; expected: 204, then 201.

### Deletion and Isolation

14. **Refuse removal of an in-use product** — In admin, attempt to delete a product referenced by one or more lines. Expected: a `Cannot delete product` confirmation listing the protected inventory lines; the product remains and the inventories stay viewable.
15. **Remove an unreferenced product** — Delete the lines that reference a product, then delete the product in admin. Expected: the product is removed, and no inventory is affected.
16. **Remove a line** — DELETE `/inventory/{inventory_id}/lines/{line_id}/`. Expected: 204; the line disappears, the inventory remains, and the product remains in the catalog.
17. **Delete an inventory** — DELETE `/inventory/{inventory_id}/`. Expected: 204 and its former line URLs return 404; referenced products remain.
18. **Enforce ownership** — As the second customer, GET, POST, or DELETE the first customer's inventory and line URLs. Expected: 404 in every case and nothing changed.
19. **Require authentication for line operations** — Repeat a line or inventory request while logged out. Expected: authentication rejection.

## Post-Validation Checks

- Review the generated migrations before applying them: the first migration must delete old inventory lines before the product relation is made required; migrations `0001`-`0003` must be untouched.
- Run `ruff format` and `ruff check`; both should pass.
- Spot-check that catalog and inventory views feel immediate under normal local use; no numeric performance target is defined.
