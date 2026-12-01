# API Contract: Product-Linked Inventory Lines

Base path for lines: `/inventory/{inventory_pk}/lines/` (unchanged). Authentication: existing Django session authentication. All endpoints require an authenticated customer.

## Inventory Endpoints (paths and fields unchanged)

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/inventory/` | List the customer's inventories |
| POST | `/inventory/` | Create an inventory |
| GET | `/inventory/{id}/` | Retrieve one inventory, including its lines |
| PUT/PATCH | `/inventory/{id}/` | Update the inventory's title/description |
| DELETE | `/inventory/{id}/` | Delete the inventory and its lines |

Intentional payload change: each entry in the `lines` array no longer contains line-owned `name`, `description`, `price`, or `slots`; it contains the linked product details instead, as required by the feature specification. No inventory field is removed or renamed.

## Line Endpoints

| Method | Path | Purpose | Success |
|--------|------|---------|---------|
| GET | `/inventory/{inventory_pk}/lines/` | List lines in one owned inventory | 200 with line array |
| POST | `/inventory/{inventory_pk}/lines/` | Add a line referencing an existing product | 201 with created line |
| GET | `/inventory/{inventory_pk}/lines/{line_pk}/` | Retrieve one line | 200 with line |
| DELETE | `/inventory/{inventory_pk}/lines/{line_pk}/` | Remove a line | 204 with no body |
| PUT/PATCH | `/inventory/{inventory_pk}/lines/{line_pk}/` | Attempt to change a line | 405 Method Not Allowed |

A line has no mutable fields. A customer who wants a different product deletes the line and creates a new one. There is no standalone cross-inventory line listing.

## Line Representation

```json
{
  "id": 12,
  "product": {
    "id": 3,
    "name": "Desk lamp",
    "description": "Small lamp for the reading corner",
    "price": "24.99",
    "slots": 2,
    "created_at": "2026-12-01T10:00:00Z",
    "updated_at": "2026-12-01T10:00:00Z"
  },
  "created_at": "2026-12-01T10:05:00Z",
  "updated_at": "2026-12-01T10:05:00Z"
}
```

The nested `product` object is read-only. Product details always reflect the current catalog values; they are not copied onto the line.

## Create Request Body

| Field | Required | Rule |
|-------|----------|------|
| `product_id` | Yes | Must reference an existing product in the shared catalog |

```json
{
  "product_id": 3
}
```

The same product may be referenced by several lines in the same inventory, and by lines in different customers' inventories. No quantity is accepted or stored.

## Error Behavior

| Situation | Response |
|-----------|----------|
| Unauthenticated request | 401 or 403, per existing DRF defaults |
| Parent inventory missing or not owned by the customer | 404 |
| Line missing or not in the owned parent inventory | 404 |
| Missing `product_id` | 400 with a field-level message |
| `product_id` does not reference a product | 400 with a field-level message such as `{"product_id": ["Product does not exist."]}`; no line is created |
| Attempt to change a line | 405; no change |
| Attempt to modify the catalog through `/products/` | 405; no change |

Validation errors use the same field-keyed format as the existing inventory endpoints. Unauthorized resources are reported as missing so ownership is not revealed.

## Notes

- Session-authenticated write requests follow Django's standard CSRF behavior in the browsable API.
- Deleting an inventory removes its lines and leaves referenced products in the catalog.
- Deleting a product that is still referenced is refused in the admin site, so no line can point at a missing product.
- See [data-model.md](../data-model.md) for storage rules and [quickstart.md](../quickstart.md) for validation scenarios.
