# Data Model: Inventory Lines

## Inventory (existing, unchanged)

| Field | Type | Rules |
|-------|------|-------|
| `id` | Integer primary key | Generated |
| `title` | Character, max 100 | Required; unique per owner ignoring case |
| `description` | Text | Optional; may be empty |
| `owner` | Foreign key to user | Required; customer who owns the inventory |
| `created_at` | DateTime | Set on creation |
| `updated_at` | DateTime | Set on update |

Relationship: one inventory has many lines through `InventoryLine.inventory` (`related_name="lines"`).

## Inventory Line (new)
V
| Field | Type | Rules |
|-------|------|-------|
| `id` | Integer primary key | Generated |
| `inventory` | Foreign key to `Inventory` | Required; `on_delete=CASCADE`; `related_name="lines"` |
| `name` | Character, max 100 | Required; stripped before validation; non-empty; unique per inventory ignoring case |
| `description` | Text | Optional; may be empty |
| `price` | Decimal, 10 digits with 2 decimal places | Required; non-negative |
| `slots` | Positive integer | Required; at least 1; represents slots occupied, not a position |
| `created_at` | DateTime | Set on creation |
| `updated_at` | DateTime | Set on update |

Ordering: newest first by `created_at`, matching the existing `Inventory` model.

## Customer (existing authentication user)

A customer owns inventories and, indirectly, the lines within them. No new user fields are added.

## Relationships and Lifecycle

- An `Inventory` has zero or more `InventoryLine` records.
- Each `InventoryLine` belongs to exactly one `Inventory`.
- Deleting an inventory removes all of its lines (database cascade). Deleting a line does not affect the inventory or its other lines.
- There are no intermediate states or state transitions beyond create, update, and delete.

## Constraints and Validation

- Database constraint: case-insensitive uniqueness of `name` within one inventory, implemented as `UniqueConstraint(Lower("name"), "inventory")`.
- Serializer validation mirrors the uniqueness rule with a clear field error and rejects whitespace-only names.
- `price` rejects negative values and more than two decimal places.
- `slots` rejects zero, negative, and fractional values.
- All create and update operations use the same validation rules.
- Every queryset is filtered to the requesting customer's ownership; other customers' resources behave as missing.

## Notes

- `Inventory` has no capacity field in this feature; slot counts are informational and no over-capacity validation is performed.
- Currency selection and conversion are out of scope; `price` is stored as a plain decimal amount.
- No fields are removed or renamed on existing models, preserving the current API contract.
