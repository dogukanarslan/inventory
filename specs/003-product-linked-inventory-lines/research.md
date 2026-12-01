# Research: Products Linked to Inventory Lines

This document resolves every design choice for the feature. The specification contains no open `NEEDS CLARIFICATION` items; the decisions below record the chosen approach, rationale, and rejected alternatives.

## Runtime and Dependencies

- **Decision**: Use the existing Python 3.13, Django 6.1.3, djangorestframework 3.18.3, django-environ 0.14.0, psycopg 3.3.9, PostgreSQL, and ruff 0.17.6 stack without changes.
- **Rationale**: The constitution fixes Python/Django/DRF/PostgreSQL and forbids new dependencies without discussion. The feature needs only Django models, DRF serializers/views, and the built-in admin.
- **Alternatives considered**: A separate catalog service, a nested-router package, or a test framework were rejected because they add dependencies or scope beyond the spec.

## Product Model Location

- **Decision**: Add `Product` to the existing `inventory` app.
- **Rationale**: Products are part of the inventory domain and reuse the app's migration history, serializers, views, and admin. A single app keeps the change small and avoids a new app registration and migration graph.
- **Alternatives considered**: A separate `catalog` app was rejected as unnecessary structure for one model; storing products as a JSON field or per-customer rows was rejected because the catalog is shared, relational, and referenced by many lines.

## Shared Catalog and Ownership

- **Decision**: Products have no owner. One global `Product` table is read by every authenticated customer.
- **Rationale**: Clarification 2026-11-30 specifies a shared global catalog and read-only customer access. FR-002 forbids per-customer product sets.
- **Alternatives considered**: Per-customer products were rejected by the clarification; duplicating product details per line was rejected because it would break the single-source-of-truth requirement.

## Inventory Line Shape

- **Decision**: `InventoryLine` holds only `inventory`, `product`, `created_at`, and `updated_at`. The `name`, `description`, `price`, `slots`, and per-inventory name-uniqueness constraint are removed.
- **Rationale**: FR-006/FR-009 require line details to come from the product and forbid a quantity. A line is one occurrence of a product, so duplicate references to the same product are allowed.
- **Alternatives considered**: Keeping copied product fields was rejected because it creates divergent data. Adding a `quantity` field was rejected by FR-009. A unique `(inventory, product)` constraint was rejected because the spec allows several lines for the same product in one inventory.

## Product API Surface

- **Decision**: Expose `GET /products/` and `GET /products/{id}/` through a `ReadOnlyModelViewSet`. All writes to that route return `405 Method Not Allowed`. Administrators maintain products only in the existing Django admin site.
- **Rationale**: FR-003/FR-004 require authenticated read access for customers and no customer writes. A read-only viewset is the smallest DRF construct that enforces this; the admin site already provides the staff-only maintenance surface named in the spec.
- **Alternatives considered**: A full `ModelViewSet` with admin permission checks was rejected as extra logic; custom write endpoints were rejected because the spec places maintenance in the admin site. Product API writes must not be confused with admin maintenance.

## URL Placement for Products

- **Decision**: Mount products at the top level under `/products/` using a dedicated `inventory/product_urls.py` module included from `config/urls.py`.
- **Rationale**: Product URLs are shared catalog resources, not nested under a customer's inventory. A separate URL module avoids a route collision with the existing empty-prefix inventory router and keeps `inventory/urls.py` focused on ownership-scoped inventory routes.
- **Alternatives considered**: `/inventory/products/` was rejected because the existing inventory router's detail pattern can match non-numeric segments and the path misrepresents shared resources. Adding a nested-router dependency was rejected.

## Line Creation and Representation

- **Decision**: Line creation accepts a write-only `product_id` that must reference an existing product. Line responses return a nested read-only `product` object containing the product's `id`, `name`, `description`, `price`, `slots`, `created_at`, and `updated_at`.
- **Rationale**: FR-007 requires connecting to an existing product and rejecting unknown references. FR-008 requires product details whenever an inventory is viewed. A nested object makes the source of truth explicit and avoids duplicating fields in the line payload.
- **Alternatives considered**: Flattening product fields onto the line response was rejected because it obscures the relation and encourages clients to treat the data as line-owned. Accepting free-form product data on creation was rejected because lines may only reference existing products.

## Line Mutability

- **Decision**: Remove `PUT` and `PATCH` from the line routes. Lines can be listed, created, retrieved, and deleted only. Attempts to change a line's product receive `405 Method Not Allowed`; the customer must delete the line and create a new one.
- **Rationale**: After the product fields move to `Product`, a line has no mutable fields. FR-018 forbids changing the product. Removing update routes enforces the rule structurally instead of keeping a no-op endpoint.
- **Alternatives considered**: Keeping `PUT`/`PATCH` and rejecting only product changes was rejected because it leaves a meaningless update surface. Allowing line updates by deleting and recreating the row under the hood was rejected as hidden behavior.

## Product Deletion Behavior

- **Decision**: Use `on_delete=models.PROTECT` for `InventoryLine.product`. The Django admin's protected-object handling reports that the product is in use and refuses deletion; removal succeeds once no line references the product.
- **Rationale**: FR-011/FR-013 and SC-006 require that no line ever points to a missing product. `PROTECT` enforces this at the database level and works across customers. The admin already renders a clear protected-object error.
- **Alternatives considered**: `CASCADE` was rejected because it would silently delete other customers' inventory lines. `SET_NULL` was rejected because it would leave lines without a product, violating FR-011. Deleting the line when a product is removed was rejected by the spec's refusal requirement.

## Product Validation

- **Decision**: Define `name` as `CharField(max_length=100)`, `description` as blank-allowed `TextField`, `price` as `DecimalField(max_digits=10, decimal_places=2)` with `MinValueValidator(0)`, and `slots` as `PositiveIntegerField` with `MinValueValidator(1)`. Allow duplicate names. No database uniqueness constraint is added.
- **Rationale**: FR-005/FR-012 and the edge cases require these exact rules and explicitly allow shared names. Reusing the former line rules keeps the data consistent after the move. The admin's model form strips and rejects blank names and enforces the field limits.
- **Alternatives considered**: A unique name constraint was rejected by FR-012. Integer cents or floating-point prices were rejected because decimal storage is already established. A fixed description length or currency field was rejected as unspecified.

## Ordering

- **Decision**: Order products and inventory lines by `-created_at`, newest first.
- **Rationale**: This matches the existing `Inventory` ordering and gives deterministic list responses without inventing a business rule.
- **Alternatives considered**: Alphabetical product ordering was rejected because the spec does not request it; leaving ordering undefined was rejected because responses would be non-deterministic.

## Authorization and Error Behavior

- **Decision**: Reuse the project's default `IsAuthenticated` permission and session authentication. Inventory and line access remains scoped through `get_owned_inventory`; missing or foreign inventories return `404`. Unknown products on line creation return `400` with a field-level message. Product writes return `405`.
- **Rationale**: FR-015/FR-016/FR-017 require authentication, ownership isolation, and clear errors. Returning `404` for foreign resources avoids revealing ownership. The field-keyed error shape matches existing endpoints.
- **Alternatives considered**: A new permission class or token authentication was rejected as unnecessary. `403` for foreign inventories was rejected because it confirms the resource exists. A custom error envelope was rejected because it would break the established contract.

## Migration Strategy and Destructive Reset

- **Decision**: Generate two reviewed migrations. The first creates `Product`, deletes every existing `InventoryLine` row through `RunPython`, removes the old fields and uniqueness constraint, and adds a temporary nullable `product` foreign key. The second alters `product` to non-null after the table is empty. Migrations `0001`-`0003` are never edited.
- **Rationale**: The spec explicitly approves discarding pre-existing line data (FR-014, Assumptions), so the reset is intentional rather than accidental. Deleting rows before adding the non-null relation avoids a fabricated default product and guarantees no line is left without a product. Two generated migrations keep each schema step reviewable and avoid a hand-written monolithic migration.
- **Alternatives considered**: Migrating old line fields into products was rejected by the clarification and FR-014. Adding a non-null relation with a placeholder default product was rejected because it would create data the spec does not want. Editing old migrations was rejected by the constitution. A single hand-written migration was rejected in favor of Django-generated, reviewable steps.

## Performance and Scale

- **Decision**: No numeric performance target is added. Use `select_related("product")` for line querysets and prefetch lines with their products when serializing an inventory, so a catalog view or inventory view does not issue a query per line.
- **Rationale**: The spec defines no SLO, but FR-008 makes product data part of every line response; preloading avoids an obvious N+1 pattern while keeping the implementation small.
- **Alternatives considered**: Inventing a latency target or adding pagination was rejected as unsupported by the spec. Caching the catalog was rejected as premature for a single small table.

## Verification Approach

- **Decision**: Manual end-to-end verification in `quickstart.md`, plus `ruff format` and `ruff check`; no automated test framework.
- **Rationale**: Automated tests are out of scope per the constitution, while formatting and linting are required.
- **Alternatives considered**: Adding pytest or DRF test modules was rejected because it introduces dependencies and work explicitly deferred by the project.

All design choices are resolved; no `NEEDS CLARIFICATION` markers remain.
