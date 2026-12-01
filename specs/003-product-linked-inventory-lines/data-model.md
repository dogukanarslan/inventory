# Data Model: Products Linked to Inventory Lines

## Product (new, shared catalog)

| Field | Type | Rules |
|-------|------|-------|
| `id` | Big integer primary key | Generated |
| `name` | Character, max 100 | Required; non-empty after trimming; not unique |
| `description` | Text | Optional; may be empty |
| `price` | Decimal, 10 digits with 2 decimal places | Required; at least 0; more than two decimal places rejected |
| `slots` | Positive integer | Required; whole number, at least 1; represents slots occupied, not a position or quantity |
| `created_at` | DateTime | Set on creation |
| `updated_at` | DateTime | Set on update |

Ordering: newest first by `created_at`.

Maintenance surface: the Django admin site only, restricted to staff users. Customer API access is read-only.

## Inventory Line (existing, revised)

| Field | Type | Rules |
|-------|------|-------|
| `id` | Big integer primary key | Generated |
| `inventory` | Foreign key to `Inventory` | Required; `on_delete=CASCADE`; `related_name="lines"` |
| `product` | Foreign key to `Product` | Required; `on_delete=PROTECT`; `related_name="lines"` |
| `created_at` | DateTime | Set on creation |
| `updated_at` | DateTime | Set on update |

Removed from this model: `name`, `description`, `price`, `slots`, and the case-insensitive per-inventory name uniqueness constraint.

Ordering: newest first by `created_at`.

A line represents exactly one occurrence of a product. It stores no quantity. The same product may be referenced by several lines in the same inventory and by lines in different customers' inventories. A line's product cannot be changed; the line is deleted and recreated instead. No `PUT`/`PATCH` route is exposed for lines.

## Inventory (existing, unchanged)

| Field | Type | Rules |
|-------|------|-------|
| `id` | Big integer primary key | Generated |
| `title` | Character, max 100 | Required; unique per owner ignoring case |
| `description` | Text | Optional; may be empty |
| `owner` | Foreign key to user | Required; customer who owns the inventory |
| `created_at` | DateTime | Set on creation |
| `updated_at` | DateTime | Set on update |

Relationship: one inventory has many inventory lines through `InventoryLine.inventory`.

## Customer and Administrator (existing roles)

- **Customer**: An authenticated user who owns inventories and, through them, inventory lines. Customers may list and view the shared catalog but cannot create, change, or remove products.
- **Administrator**: The project's existing staff user. Administrators maintain products through the Django admin site. No new role or permission model is introduced.

## Relationships and Lifecycle

```text
User (owner) 1 ─── * Inventory 1 ─── * InventoryLine * ─── 1 Product
```

- Each `InventoryLine` belongs to exactly one `Inventory` and exactly one `Product`.
- Deleting an inventory removes its lines through the database cascade; referenced products remain in the catalog.
- Deleting a line removes only that line; the inventory and product remain.
- Deleting a product is refused while any line references it. Once no line references the product, it can be removed without affecting any inventory.
- Changing a product's details changes what every referencing line displays on the next read; no line data is copied or synchronized.
- There are no intermediate states or state transitions beyond product maintenance and line create/read/delete.

## Constraints and Validation

- `Product.name` is not unique; products are distinguished by `id` (FR-012).
- `Product.price` rejects negative values and values with more than two decimal places.
- `Product.slots` rejects zero, negative, and fractional values.
- `Product.description` may be blank.
- Admin product forms enforce required, trimmed names and the field limits.
- Line creation requires an existing product; an unknown `product_id` returns a field-level validation error and creates no line.
- `InventoryLine.product` uses `PROTECT`, so no inventory line can be left pointing at a missing product.
- Every inventory and line queryset is scoped to the requesting customer; other customers' resources behave as missing.

## Data Reset

- Pre-existing inventory lines are deleted by the feature migration.
- No products are created from old line data.
- The catalog and line tables start empty after the migration, as explicitly approved by the spec.

## Notes

- `Inventory` has no capacity field; product slot counts are informational and no over-capacity validation is performed.
- Currency selection and conversion are out of scope; `price` is a plain decimal amount.
- Product names need not be unique, matching the clarification that variants may share a name.
