---

description: "Task list for Inventory Lines feature implementation"
---

# Tasks: Inventory Lines

**Input**: Design documents from `/specs/002-add-inventory-lines/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: No automated test tasks are included. The specification states automated tests are out of scope, and no TDD approach was requested. Manual verification is covered by `quickstart.md`.

**Organization**: Tasks are grouped by user story so each story can be implemented and tested independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story the task belongs to (US1, US2)
- Each task includes an exact file path

## Path Conventions

This is a single Django project at the repository root:

- `config/` — project settings and URLs
- `inventory/` — existing Django app containing models, serializers, services, views, URLs, and migrations
- No `src/`, `tests/`, or frontend directory is introduced

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the existing project matches the implementation plan and record tooling expectations.

- [X] T001 Verify existing Django/DRF/PostgreSQL setup and dependency versions in `requirements.txt`, `config/settings.py`, and `.env.example` match plan.md Technical Context (Python 3.13, Django 6.1.3, DRF 3.18.3, psycopg 3.3.9)
- [X] T002 [P] Add ruff format/check instructions to `README.md` per plan.md and the project constitution

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core data model, helpers, migration, and routing that MUST exist before either user story can be implemented.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T003 Add `InventoryLine` model in `inventory/models.py` with `InventoryLine.inventory` (data-model.md), `InventoryLine.name` (data-model.md), `InventoryLine.description` (data-model.md), `InventoryLine.price` (data-model.md), `InventoryLine.slots` (data-model.md), `InventoryLine.created_at` (data-model.md), and `InventoryLine.updated_at` (data-model.md), including case-insensitive uniqueness of name per inventory
- [X] T004 [P] Create `inventory/services.py` with owned-inventory lookup and duplicate-line-name helpers per `research.md` and `plan.md`
- [X] T005 Generate and review the additive migration in `inventory/migrations/0003_inventoryline.py` per `plan.md`; do not modify `inventory/migrations/0001_initial.py` or `inventory/migrations/0002_alter_inventory_options_inventory_created_at_and_more.py` (depends on T003)
- [X] T006 [P] Add nested line URL paths in `inventory/urls.py` per `contracts/inventory-lines.md`

**Checkpoint**: Foundation ready — user story implementation can now begin.

---

## Phase 3: User Story 1 - Add and View Inventory Lines (Priority: P1) 🎯 MVP

**Goal**: An authenticated customer can add a line with name, description, price, and slots to their own inventory and see all four details when viewing that inventory.

**Independent Test**: Create a line under an owned inventory, then view the inventory and the line endpoints and confirm all four details appear; confirm another customer's inventory returns a not-found response.

### Implementation for User Story 1

- [X] T007 [P] [US1] Add `InventoryLineSerializer` in `inventory/serializers.py` with validation for `InventoryLine.name` (data-model.md), `InventoryLine.description` (data-model.md), `InventoryLine.price` (data-model.md), and `InventoryLine.slots` (data-model.md) per `contracts/inventory-lines.md`
- [X] T008 [US1] Implement owner-scoped `list`, `create`, and `retrieve` actions in `InventoryLineViewSet` in `inventory/views.py`, resolving the parent inventory through `inventory/services.py` (depends on T004, T006, T007)
- [X] T009 [US1] Include the read-only `lines` array in `InventorySerializer` in `inventory/serializers.py` per FR-009 and `contracts/inventory-lines.md` (depends on T007)

**Checkpoint**: User Story 1 is fully functional and independently testable via quickstart scenarios 1–4 and 7–10.

---

## Phase 4: User Story 2 - Update and Remove Inventory Lines (Priority: P2)

**Goal**: An authenticated customer can change a line's details or remove it, with the same validation and ownership rules as creation.

**Independent Test**: Change a line's price and slots and confirm the new values appear in the inventory; remove the line and confirm the inventory and its other lines remain.

### Implementation for User Story 2

- [X] T010 [US2] Implement `update`, `partial_update`, and `destroy` actions in `InventoryLineViewSet` in `inventory/views.py` per FR-007, FR-008, and FR-010 (depends on T008)
- [X] T011 [US2] Update duplicate-name validation to exclude the current line on update in `inventory/services.py` and `inventory/serializers.py` per FR-004 and FR-007 (depends on T004, T007)
- [X] T012 [US2] Verify cascade delete behavior for `InventoryLine.inventory` in `inventory/models.py` and `inventory/migrations/0003_inventoryline.py` per FR-011 (depends on T003, T005)

**Checkpoint**: User Stories 1 and 2 are both independently functional.

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Final consistency, formatting, and manual verification.

- [X] T013 [P] Run `ruff format` and `ruff check` on changed files in `inventory/` per `plan.md`
- [X] T014 Run the end-to-end validation scenarios in `quickstart.md`
- [X] T015 [P] Confirm `requirements.txt` contains only the approved ruff dev dependency and no new runtime dependencies per `plan.md`
- [X] T016 Review the Constitution Check gates in `plan.md` after implementation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phases 3–4)**: Both depend on Foundational completion; they can be done in priority order or in parallel if capacity allows
- **Polish (Phase 5)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2); no dependency on US2
- **User Story 2 (P2)**: Can start after Foundational (Phase 2); reuses US1's viewset and serializer but is independently testable

### Within Each User Story

- Serializers before viewset actions
- Services before serializer/viewset integration that uses them
- Core implementation before manual validation
- Story complete before moving to the next priority

### Parallel Opportunities

- T002, T004, T006, T007, T013, and T015 are marked `[P]` because they touch different files or have no incomplete dependencies
- After Phase 2, US1 and US2 can proceed in parallel if different developers are assigned
- T008 and T009 touch different concerns but share `inventory/serializers.py` indirectly through T007, so they are sequenced

---

## Parallel Example: User Story 1

```bash
# These can run together after Phase 2:
Task: "Add InventoryLineSerializer in inventory/serializers.py"
Task: "Add nested line URL paths in inventory/urls.py"

# Then implement the viewset:
Task: "Implement owner-scoped list, create, and retrieve actions in inventory/views.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE** using quickstart scenarios 1–4, 7–10
5. Deploy/demo the MVP if ready

### Incremental Delivery

1. Setup + Foundational → foundation ready
2. Add US1 → validate independently → deploy/demo (MVP)
3. Add US2 → validate independently → deploy/demo
4. Each story adds value without breaking the previous one

### Parallel Team Strategy

With multiple developers:

1. Complete Setup and Foundational together
2. After Foundation:
   - Developer A: User Story 1
   - Developer B: User Story 2
3. Integrate and validate each story independently

---

## Notes

- `[P]` tasks involve different files or no blocking dependencies
- `[Story]` labels map tasks to user stories for traceability
- Do not add automated test tasks unless the specification or user explicitly requests them
- Commit after each logical group of tasks
- Stop at any checkpoint to validate a story independently
- Avoid vague tasks, same-file conflicts, and cross-story dependencies that break independence
