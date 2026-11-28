# Tasks: Inventory Management

**Input**: `/specs/001-inventory-crud/spec.md` and `/specs/001-inventory-crud/plan.md`

**Tests**: None, per the constitution.

**Format**: `[ID] [Story] Description`. Tasks run in order unless noted.

## Phase 1: Setup

- [X] T001 Add the `REST_FRAMEWORK` block (session authentication, `IsAuthenticated` default) to `config/settings.py`
- [X] T002 Delete the existing test rows from the `Inventory` table

---

## Phase 2: Foundational (blocks all user stories)

**Purpose**: Update the model so ownership, timestamps, and uniqueness exist before any endpoint uses them.

- [X] T003 Update `Inventory` in `inventory/models.py`: add `owner` (FK to `settings.AUTH_USER_MODEL`, `CASCADE`), `created_at`, `updated_at`, make `description` `TextField(blank=True)`, add `Meta` ordering `-created_at` and a `UniqueConstraint(Lower("title"), "owner")` for case-insensitive uniqueness per customer
- [X] T004 Generate the migration with `makemigrations` (enter any one-off default when prompted), review the file, and apply it with `migrate`

**Checkpoint**: The database has the new fields and constraint.

---

## Phase 3: User Story 1 - Create and View Inventories (Priority: P1) 🎯 MVP

**Goal**: A customer can create inventories and view their own list and details.

**Independent Test**: Log in via `/admin/`, create an inventory, then confirm it appears in the list, its details can be retrieved, another user's inventory returns 404, and a duplicate title is rejected.

- [X] T005 [US1] Update `InventorySerializer` in `inventory/serializers.py`: replace `fields = "__all__"` with `id`, `title`, `description`, `created_at`, `updated_at`; make the two timestamps read-only
- [X] T006 [US1] Add `validate_title` to `inventory/serializers.py`: reject blank titles and case-insensitive duplicates among the requesting user's inventories (read the user from `self.context["request"]`)
- [X] T007 [US1] Replace `InventoryView` in `inventory/views.py` with `InventoryViewSet(ModelViewSet)`: `get_queryset` returns only the requesting user's inventories, `perform_create` sets `owner=request.user`
- [X] T008 [US1] Replace the single `path` in `inventory/urls.py` with a `SimpleRouter` registered at the empty prefix
- [X] T009 [US1] Manually verify the US1 independent test above, including that an unauthenticated request is rejected

**Checkpoint**: Create, list, and retrieve work, scoped to the owner.

---

## Phase 4: User Story 2 - Update and Delete Inventories (Priority: P2)

**Goal**: A customer can edit or permanently delete their own inventories.

**Independent Test**: Update an inventory and confirm the change; delete one and confirm it is gone; confirm another user's inventory cannot be changed or deleted.

- [X] T010 [US2] Make `validate_title` in `inventory/serializers.py` exclude the instance being updated, so saving an inventory with its own title does not fail, while renaming to another of the customer's titles is still rejected
- [X] T011 [US2] Manually verify the US2 independent test above, including `PUT`, `PATCH`, and `DELETE` on `<id>/`

**Checkpoint**: Both stories work.

---

## Phase 5: Polish

- [X] T012 Run `ruff format` and `ruff check` on the changed files
- [X] T013 Confirm no migration other than the new one was changed, and that `git status` shows no leftover agent files before committing

---

## Dependencies & Execution Order

- Phase 1 first, with T002 before T004 so the migration runs on an empty table
- Phase 2 blocks everything else
- US1 before US2, since US2 changes code that US1 creates
- Within US1: T005 and T006 (serializer), then T007 (views), then T008 (urls), then T009

## Notes

- `ModelViewSet` provides update and delete as soon as T007 is done, so US2 mainly adds the validation fix and verification.
- Commit after each phase.