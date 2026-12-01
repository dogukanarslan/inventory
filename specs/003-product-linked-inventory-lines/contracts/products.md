# API Contract: Product Catalog

Base path: `/products/`. Authentication: existing Django session authentication. Every endpoint requires an authenticated customer.

## Endpoints

| Method | Path | Purpose | Success |
|--------|------|---------|---------|
| GET | `/products/` | List the shared catalog | 200 with product array |
| GET | `/products/{id}/` | Retrieve one product | 200 with product |
| POST/PUT/PATCH/DELETE | `/products/...` | Attempt customer maintenance | 405 Method Not Allowed |

The product API is deliberately read-only. Products are created, changed, and removed only in the Django admin site by staff users. A non-administrator customer therefore cannot modify the catalog through the API.

No pagination is applied, matching the existing inventory endpoints.

## Product Representation

```json
{
  "id": 3,
  "name": "Desk lamp",
  "description": "Small lamp for the reading corner",
  "price": "24.99",
  "slots": 2,
  "created_at": "2026-12-01T10:00:00Z",
  "updated_at": "2026-12-01T10:00:00Z"
}
```

## Product Rules

| Field | Required | Rule |
|-------|----------|------|
| `name` | Yes | Non-empty after trimming; at most 100 characters; duplicates allowed |
| `description` | No | May be empty |
| `price` | Yes | Non-negative; at most two decimal places |
| `slots` | Yes | Whole number, at least 1 |

These rules are enforced by the admin product form and the model fields. They apply equally when a product is changed.

## Error Behavior

| Situation | Response |
|-----------|----------|
| Unauthenticated request | 401 or 403, per existing DRF defaults |
| Product missing | 404 |
| Any customer create/change/remove attempt | 405 with no catalog change |
| Invalid product details submitted in admin | Admin form error; nothing is stored |

## Catalog Maintenance (admin site, not API)

| Action | Outcome |
|--------|---------|
| Add a product | Product becomes visible to all customers |
| Change product details | Every line referencing the product shows the new details on the next read |
| Remove an unreferenced product | Product disappears from the catalog |
| Remove a product referenced by any line | Refused with a clear in-use/protected-object message; product remains and inventories stay viewable |

## Notes

- Session-authenticated requests follow Django's standard CSRF behavior in the browsable API.
- The API is not versioned; the product endpoints are a new additive surface.
- See [data-model.md](../data-model.md) for storage rules and [quickstart.md](../quickstart.md) for validation scenarios.
