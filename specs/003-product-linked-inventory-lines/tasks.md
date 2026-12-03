# Tasks: Products Linked to Inventory Lines

**Input**: Design documents from `/specs/003-product-linked-inventory-lines/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: No automated test tasks are generated. Automated tests are out of scope per the project constitution; verification is manual through `quickstart.md`.

**Organization**: Tasks are grouped by user story so each story can be implemented, validated, and delivered independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel with other marked tasks (different files, no incomplete dependencies)
- **[Story]**: User story label (`US1`, `US2`, `US3`, `US4`)
- Every task includes an exact file path or a concrete command target

## Path Conventions

Single Django project at the repository root:

- `config/` — project settings and root URL configuration
- `inventory/` — the existing Django app containing models, serializers, views, URLs, services, and admin
- `inventory/migrations/` — generated Django migrations
- `specs/003-product-linked-inventory-lines/` — feature design documents

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the existing project baseline before changing the inventory domain.

- [ ] T001 Verify the local Python/PostgreSQL environment, `.env`, and installed dependencies from `requirements.txt`; confirm no new dependency is required.
- [ ] T002 [P] Review the current inventory baseline in `inventory/models.py`, `inventory/serializers.py`, `inventory/views.py`, `inventory/urls.py`, `inventory/services.py`, and `inventory/admin.py`, and confirm migrations `0001`-`0003` are applied and unmodified.
- [ ] T003 [P] Confirm the existing ruff configuration in `pyproject.toml` and run a baseline `ruff format --check` and `ruff check`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Add the shared product schema and revise inventory lines. Every user story depends on this phase.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [ ] T004 Add the `Product` model in `inventory/models.py` with `name`, `description`, `price`, `slots`, `created_at`, and `updated_at`, plus newest-first ordering, following `data-model.md` `Product.name`, `Product.description`, `Product.price`, `Product.slots`, `Product.created_at`, and `Product.updated_at`; do not add a uniqueness constraint on `name`.
- [ ] T005 Revise `InventoryLine` in `inventory/models.py`: remove `name`, `description`, `price`, `slots`, and `unique_inventory_line_name_per_inventory`; add `product` as a `ForeignKey(Product, on_delete=PROTECT, related_name="lines")`, temporarily allowing null only so migration `0004` can be generated, while preserving `inventory` per `data-model.md` `InventoryLine.inventory`, `InventoryLine.product`, `InventoryLine.created_at`, and `InventoryLine.updated_at`.
- [ ] T006 Generate `inventory/migrations/0004_create_product_and_reset_inventory_lines.py` with `python manage.py makemigrations inventory`, then insert a `RunPython` operation that deletes all existing `InventoryLine` rows before the old fields are removed; review that the migration creates `Product`, removes the old constraint and fields, and adds the temporary nullable product foreign key. Do not edit migrations `0001`-`0003`.
- [ ] T007 Set the final `InventoryLine.product` field to `null=False` in `inventory/models.py`, matching `data-model.md` `InventoryLine.product`, and run `python manage.py makemigrations inventory` to generate the follow-up migration.
- [ ] T008 Generate `inventory/migrations/0005_inventoryline_product_required.py` and review that it only makes `InventoryLine.product` non-null after migration `0004` has emptied the line table; ensure no placeholder product or default is introduced.
- [ ] T009 Apply the migrations in `inventory/migrations/` to the local development database with `python manage.py migrate`, then run `python manage.py makemigrations --check --dry-run` and confirm the line table is empty while `Product` exists.

**Checkpoint**: The shared product schema and revised line relation exist and are migrated; user stories can now proceed.

---

## Phase 3: User Story 1 - Browse the Shared Product Catalog (Priority: P1) 🎯 MVP

**Goal**: An authenticated customer can list and view the shared product catalog, while customer writes are rejected.

**Independent Test**: Seed at least one product through the Django shell, then authenticate as a customer and GET `/products/` and `/products/{id}/`; confirm the details appear, an unauthenticated request is rejected, and POST/PUT/PATCH/DELETE return 405 without changing the catalog.

### Implementation for User Story 1

- [ ] T010 [US1] Add `ProductSerializer` in `inventory/serializers.py` exposing `id`, `name`, `description`, `price`, `slots`, `created_at`, and `updated_at` as read-only output, following `data-model.md` `Product.id`, `Product.name`, `Product.description`, `Product.price`, `Product.slots`, `Product.created_at`, and `Product.updated_at`.
- [ ] T011 [US1] Add `ProductViewSet` in `inventory/views.py` as a `ReadOnlyModelViewSet` using `Product.objects.all()` and `ProductSerializer`; rely on the existing default `IsAuthenticated` permission and do not add write methods.
- [ ] T012 [US1] Create `inventory/product_urls.py` with a `SimpleRouter` registering `""` to the read-only `ProductViewSet` with basename `product`, and include it at `path("products/", include("inventory.product_urls"))` in `config/urls.py`.
- [ ] T013 [US1] Validate the catalog behavior using `quickstart.md` scenarios 2-4: list and retrieve a seeded product, reject unauthenticated reads, and confirm customer write attempts to `/products/` return 405.

**Checkpoint**: User Story 1 is independently functional; the catalog is browsable and read-only for customers.

---

## Phase 4: User Story 2 - Maintain the Shared Product Catalog (Priority: P2)

**Goal**: An administrator can add, change, and remove catalog products in the existing Django admin site, and every customer sees the result.

**Independent Test**: As an administrator, create a product, change its price, and remove an unreferenced product; confirm each change is reflected in `/products/` and that a non-administrator cannot modify the catalog.

### Implementation for User Story 2

- [ ] T014 [P] [US2] Register `Product` in `inventory/admin.py` with a `ProductAdmin` that exposes `name`, `price`, `slots`, and timestamps in the list view and supports searching by name, following `data-model.md` `Product.name`, `Product.price`, and `Product.slots`; rely on Django admin's staff-only permissions.
- [ ] T015 [US2] Validate catalog maintenance using `quickstart.md` scenarios 1, 3, and 5: add and change products in admin, confirm duplicate names and a zero price are accepted, confirm invalid names/prices/slot counts are rejected, and confirm non-administrators cannot write through `/products/`.

**Checkpoint**: User Story 2 is independently functional; administrators can maintain the shared catalog.

---

## Phase 5: User Story 3 - Attach Products to Inventory Lines (Priority: P3)

**Goal**: A customer adds lines that reference existing catalog products and sees each line's product details whenever the inventory is viewed; duplicate product references are allowed and lines cannot be changed.

**Independent Test**: Create a product, add a line to an owned inventory with its `product_id`, and confirm the line appears with the product's name, description, price, and slot count; confirm an unknown product is rejected, duplicate product lines are accepted, PUT/PATCH returns 405, and another customer receives 404.

### Implementation for User Story 3

- [ ] T016 [US3] Revise `InventoryLineSerializer` in `inventory/serializers.py` to expose a nested read-only `product` using `ProductSerializer` and a write-only required `product_id` backed by a product queryset with a clear "Product does not exist." error, following `data-model.md` `InventoryLine.product`; remove the obsolete line-name validation and keep `InventorySerializer.lines` wired to the revised serializer while leaving `Inventory.title`, `Inventory.description`, `Inventory.owner`, `Inventory.created_at`, and `Inventory.updated_at` unchanged.
- [ ] T017 [US3] Update `InventoryLineViewSet` in `inventory/views.py` to use `select_related("product")` for line querysets and remove the obsolete serializer context that existed only for line-name uniqueness validation.
- [ ] T018 [US3] Update `InventoryViewSet.get_queryset` in `inventory/views.py` to prefetch lines with their products so inventory responses include nested product details without per-line queries.
- [ ] T019 [US3] Restrict `inventory/urls.py` so line list supports only `GET` and `POST` and line detail supports only `GET` and `DELETE`; do not map `PUT` or `PATCH`.
- [ ] T020 [US3] Remove the obsolete `line_name_exists` helper from `inventory/services.py` and clean up any now-unused imports in the inventory app.
- [ ] T021 [US3] Validate product-linked lines using `quickstart.md` scenarios 7-13: create and view lines, confirm nested product details, allow duplicate product lines, reject an unknown `product_id`, confirm PUT/PATCH returns 405, and confirm ownership isolation returns 404.

**Checkpoint**: User Story 3 is independently functional; inventories show product-linked lines with current catalog details.

---

## Phase 6: User Story 4 - Remove Products Without Corrupting Inventories (Priority: P4)

**Goal**: An administrator cannot remove a product that is still referenced by inventory lines, and no inventory ever points at a missing product.

**Independent Test**: Create a product referenced by at least one line, attempt to remove it in admin, and confirm the removal is refused with a clear in-use/protected-lines message; remove the line, then confirm the product can be deleted and the inventory remains consistent.

### Implementation for User Story 4

- [ ] T022 [US4] Override `ProductAdmin.get_deleted_objects` in `inventory/admin.py` to add an explicit error message when its `protected` result is non-empty, while keeping `InventoryLine.product` deletion protection from `data-model.md` `InventoryLine.product`; do not introduce cascade or null behavior.
- [ ] T023 [US4] Validate deletion safety using `quickstart.md` scenarios 14-17: confirm a referenced product is refused with the protected-lines message, an unreferenced product can be removed, deleting a line or inventory leaves products intact, and no inventory displays a line pointing at a missing product.

**Checkpoint**: User Story 4 is independently functional; product removal cannot corrupt any customer's inventory.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final cleanup and end-to-end verification across all stories.

- [ ] T024 [P] Run `ruff format` and `ruff check` across `inventory/` and `config/`, and fix any formatting or lint issues.
- [ ] T025 [P] Review `inventory/migrations/0004_create_product_and_reset_inventory_lines.py` and `inventory/migrations/0005_inventoryline_product_required.py`; confirm migrations `0001`-`0003` are untouched and `python manage.py makemigrations --check --dry-run` reports no pending changes.
- [ ] T026 [P] Confirm `requirements.txt` has no new dependencies and `config/settings.py` authentication/permission settings remain unchanged; remove any unused imports introduced during implementation.
- [ ] T027 Run the full `quickstart.md` validation scenarios 1-19 end to end, including the destructive-migration warning, catalog maintenance, line linking, ownership isolation, and deletion behavior.
- [ ] T028 [P] Spot-check query behavior in `inventory/views.py` to confirm product and inventory-line reads use `select_related`/`prefetch_related` and do not issue per-line product queries.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; can start immediately.
- **Foundational (Phase 2)**: Depends on Setup; blocks all user stories.
- **User Stories (Phases 3-6)**: All depend on Foundational completion.
  - US1 can start immediately after Foundational.
  - US2 can start immediately after Foundational and can run in parallel with US1.
  - US3 depends on US1 because the line serializer reuses `ProductSerializer`.
  - US4 depends on US2 and US3 because it needs admin registration and referenced lines to validate deletion protection.
- **Polish (Phase 7)**: Depends on all desired user stories being complete.

### User Story Dependencies

- **User Story 1 (P1)**: Foundation only; no dependency on other stories. MVP scope.
- **User Story 2 (P2)**: Foundation only; can run in parallel with US1, but US4 depends on its admin registration.
- **User Story 3 (P3)**: Foundation + US1 (`ProductSerializer`); requires the revised line relation from Foundation.
- **User Story 4 (P4)**: Foundation + US2 (admin) + US3 (lines exist and can reference products).

### Within Each User Story

- US1: serializer → view → URL mounting → validation.
- US2: admin registration → validation.
- US3: serializer → viewset/query optimization → URL restrictions → service cleanup → validation.
- US4: admin message → deletion validation.
- Foundational model edits happen before migration generation; migration `0004` happens before `0005`.

### Parallel Opportunities

- Setup: T002 and T003 can run together.
- Foundational: tasks are mostly sequential because T004-T005 modify `inventory/models.py` and T006-T008 generate dependent migrations; T009 must follow T008.
- US2 T014 can run in parallel with US1 T010-T013 because it only edits `inventory/admin.py` and depends only on the Product model.
- Polish: T024, T025, T026, and T028 can run together after implementation is complete; T027 is the final end-to-end validation.

---

## Parallel Example: User Story 1 and User Story 2

```bash
# After Phase 2, run catalog API work and admin work in parallel:
Task: "Add ProductSerializer in inventory/serializers.py"
Task: "Register Product in inventory/admin.py with ProductAdmin"

# Continue US1 sequentially:
Task: "Add ProductViewSet in inventory/views.py"
Task: "Mount inventory/product_urls.py at /products/ in config/urls.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational schema and migrations.
3. Complete Phase 3: User Story 1.
4. **STOP and VALIDATE**: Seed a product via the shell and verify catalog browsing, read-only writes, and authentication.
5. Deploy or demo the read-only catalog if ready.

### Incremental Delivery

1. Setup + Foundational → shared product schema and revised line relation.
2. US1 → read-only catalog (MVP).
3. US2 → admin maintenance; catalog can now be populated normally.
4. US3 → customers attach products to inventory lines.
5. US4 → deletion safety and protection messaging.
6. Polish → lint, migration review, full quickstart validation.

### Migration Caution

Migration `0004` intentionally deletes all pre-existing inventory lines, as approved by `spec.md` FR-014 and the Assumptions. Apply it only to a database whose line data may be discarded, and review both migrations before applying them.

---

## Notes

- `[P]` marks tasks that can run concurrently because they touch different files and have no incomplete dependency.
- Every user story has its own checkpoint and independent test criteria.
- No test tasks are included because automated tests are out of scope for this project.
- Commit after each task or logical group, and stop at each checkpoint to validate the story independently.
