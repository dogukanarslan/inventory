# API Contract: Inventory Lines

Base path: `/inventory/` (unchanged). Authentication: existing Django session authentication. All endpoints require an authenticated customer.

Existing inventory endpoints remain available unchanged:

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/inventory/` | List the customer's inventories |
| POST | `/inventory/` | Create an inventory |
| GET | `/inventory/{id}/` | Retrieve one inventory |
| PUT/PATCH | `/inventory/{id}/` | Update one inventory |
| DELETE | `/inventory/{id}/` | Delete one inventory |

Additive change: inventory responses now include a `lines` array containing each line's `id`, `name`, `description`, `price`, `slots`, `created_at`, and `updated_at`. No existing field is removed or renamed.

## New Line Endpoints

| Method | Path | Purpose | Success |
|--------|------|---------|---------|
| GET | `/inventory/{inventory_pk}/lines/` | List lines in one owned inventory | 200 with line array |
| POST | `/inventory/{inventory_pk}/lines/` | Add a line to one owned inventory | 201 with created line |
| GET | `/inventory/{inventory_pk}/lines/{line_pk}/` | Retrieve one line | 200 with line |
| PUT | `/inventory/{inventory_pk}/lines/{line_pk}/` | Replace a line | 200 with updated line |
| PATCH | `/inventory/{inventory_pk}/lines/{line_pk}/` | Partially update a line | 200 with updated line |
| DELETE | `/inventory/{inventory_pk}/lines/{line_pk}/` | Remove a line | 204 with no body |

## Line Representation

```json
{
  "id": 12,
  "name": "Desk lamp",
  "description": "Small lamp for the reading corner",
  "price": "24.99",
  "slots": 2,
  "created_at": "2026-11-29T10:00:00Z",
  "updated_at": "2026-11-29T10:00:00Z"
}
```

Create/update request body:

| Field | Required | Rule |
|-------|----------|------|
| `name` | Yes | Non-empty after trimming; at most 100 characters; unique per inventory ignoring case |
| `description` | No | May be empty |
| `price` | Yes | Non-negative; at most two decimal places |
| `slots` | Yes | Whole number, at least 1 |

## Error Behavior

| Situation | Response |
|-----------|----------|
| Unauthenticated request | 401 or 403, per existing DRF defaults |
| Parent inventory missing or not owned by the customer | 404 |
| Line missing or not in the owned parent inventory | 404 |
| Invalid field value | 400 with field-level messages, e.g. `{"name": ["You already have a line with this name."]}` |

Validation errors use the same field-keyed format as the existing inventory endpoints. Unauthorized resources are reported as missing so ownership is not revealed.

## Notes

- Session-authenticated write requests follow Django's standard CSRF behavior in the browsable API.
- The API is not versioned; all changes are additive.
- See [data-model.md](../data-model.md) for storage rules and [quickstart.md](../quickstart.md) for validation scenarios.
