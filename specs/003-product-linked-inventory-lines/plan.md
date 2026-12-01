# Implementation Plan: Products Linked to Inventory Lines

**Branch**: `003-product-linked-inventory-lines` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/003-product-linked-inventory-lines/spec.md`

## Summary

Introduce a globally shared `Product` catalog and replace the product fields currently stored on inventory lines with a reference to a product. Products hold the name, optional description, price, slot count, and timestamps; inventory lines become thin records connecting one inventory to one product. Customers get read-only `GET` access to the catalog, administrators maintain it through the existing Django admin site, and existing nested line endpoints require a `product_id` on creation and return the linked product's details. Deleting a product that is still referenced is refused by the database relation and reported by the admin. Pre-existing inventory lines are discarded by the migration, as explicitly approved in the spec; no new dependencies or automated tests are added.

## Technical Context

**Language/Version**: Python 3.13 (venv reports 3.13.5; README requires 3.13+)

**Primary Dependencies**: Django 6.1.3, djangorestframework 3.18.3, django-environ 0.14.0, psycopg 3.3.9, PostgreSQL, ruff 0.17.6 (existing dev tool)

**Storage**: PostgreSQL, configured through environment variables (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`)

**Testing**: No automated test suite, per the project constitution. Verification is manual via [quickstart.md](quickstart.md).

**Target Platform**: Linux server running the existing Django web service

**Project Type**: Web service (REST API with Django admin)

**Performance Goals**: No numeric latency or throughput target is defined in the spec. Product and inventory-line reads use `select_related`/`prefetch_related` so showing product details does not introduce per-line queries; see [research.md](research.md).

**Constraints**: Session authentication only, with the project default `IsAuthenticated`; every inventory/line queryset scoped to the requesting customer; product catalog readable by any authenticated customer and writable only through the admin site; additive URL surface where possible; intentional line-payload change mandated by FR-006; safe, generated, reviewed migrations; one explicitly approved destructive data reset; no new runtime dependencies; secrets from environment variables; thin views with validation in serializers and reusable logic in `inventory/services.py`; format and lint with ruff.

**Scale/Scope**: One shared catalog of products; each product may be referenced by many lines across many customers and by several lines in one inventory. Inventories hold zero or more lines. No quantity field, pricing currency conversion, inventory capacity check, search, filtering, pagination, or standalone cross-inventory line listing. No migration of old line data.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle / Constraint | Gate | Result |
|------------------------|------|--------|
| I. Simplicity First | One new model and one relation in the existing app; read-only DRF viewset; no new app, router package, or abstraction | Pass |
| II. Thin Views, Logic in Services | Views expose querysets and delegate creation; nested serializers handle validation and representation; ownership helper stays in `inventory/services.py` | Pass |
| III. Stable API Contract | Product routes are additive; line routes keep their paths, but the line payload intentionally drops copied product fields and gains a nested `product`, as required by FR-006/FR-009. No accepted line `PUT`/`PATCH` remains because lines have no mutable fields. Change is documented in `contracts/`. | Pass (intentional change mandated by the spec) |
| IV. Customer Data Isolation | Product catalog is shared and read-only for customers; line querysets and parent-inventory lookup remain owner-scoped; other customers' inventories return 404 | Pass |
| V. Safe Migrations | New migrations are generated with `makemigrations` and reviewed; applied migrations `0001`-`0003` are untouched. The destructive reset of `InventoryLine` rows is explicitly approved by the spec (FR-014, Assumptions) and is isolated in the new migration. | Pass (explicit destructive-reset approval) |
| Python/Django/DRF/PostgreSQL; env secrets; no new dependencies | Reuse the existing stack and configuration unchanged | Pass |
| Extensible inventory model | Products are a separate shared model; lines are a separate related model rather than embedded fields | Pass |
| Automated tests out of scope | Manual scenarios in `quickstart.md`; no test framework or dependency added | Pass |

**Post-design re-check**: All gates still pass after Phase 1 design. The only contract change is the line payload required by the spec; the destructive data reset is explicitly approved and documented.

## Project Structure

### Documentation (this feature)

```text
specs/003-product-linked-inventory-lines/
├── plan.md              # This file (implementation plan)
├── research.md          # Phase 0 decisions and resolved design choices
├── data-model.md        # Phase 1 data model
├── contracts/           # Phase 1 API contracts
│   ├── products.md
│   └── inventory-lines.md
├── quickstart.md        # Phase 1 manual validation guide
└── tasks.md             # Generated later by /speckit.tasks (not created by /speckit.plan)
```

### Source Code (repository root)

```text
config/
└── urls.py              # Add the top-level /products/ include

inventory/
├── migrations/
│   ├── 0001_initial.py
│   ├── 0002_alter_inventory_options_inventory_created_at_and_more.py
│   ├── 0003_inventoryline.py
│   ├── 0004_create_product_and_reset_inventory_lines.py  # New; generated + reviewed
│   └── 0005_inventoryline_product_required.py            # New; generated + reviewed
├── admin.py             # Register Product with list/search configuration
├── apps.py              # Unchanged
├── models.py            # Add Product; revise InventoryLine
├── product_urls.py      # New: read-only product router included at /products/
├── serializers.py       # Add ProductSerializer; revise InventoryLineSerializer
├── services.py          # Keep ownership helper; remove obsolete line-name helper
├── urls.py              # Line routes limited to list/create/retrieve/destroy
└── views.py             # Add ProductViewSet; adjust line viewset and inventory prefetch
```

**Structure Decision**: Extend the existing single `inventory` Django app. Products are part of the inventory domain but are not owned by a customer, so they share the app's models, serializers, views, and admin while getting their own URL module mounted at `/products/`. No new Django app, frontend, test directory, or dependency is introduced.

## Complexity Tracking

No architecture or dependency exceptions. The only notable risk is the intentional removal of existing inventory-line data and line product columns; the spec explicitly approves discarding pre-existing lines (FR-014 and Assumptions) and the migration is generated, reviewed, and called out in the quickstart.
