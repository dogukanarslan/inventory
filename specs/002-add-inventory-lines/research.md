# Research: Inventory Lines

This document resolves every item that was initially unknown in `plan.md`. Each former `NEEDS CLARIFICATION` is recorded below with a decision, rationale, and rejected alternatives.

## Runtime and Dependencies

- **Decision**: Python 3.13 (venv 3.13.5), Django 6.1.3, djangorestframework 3.18.3, django-environ 0.14.0, psycopg 3.3.9, PostgreSQL. Ruff 0.17.6 was added as a dev dependency with explicit user approval and configured in a new `pyproject.toml`.
- **Rationale**: Confirmed from `README.md`, `requirements.txt`, `.venv/pyvenv.cfg`, and `config/settings.py`. The constitution requires discussion before new dependencies; the user approved ruff. The `RUF012` rule is ignored because Django `Meta` classes and migrations intentionally use mutable class attributes.
- **Alternatives considered**: Different Python/Django versions, an additional router library, and new runtime dependencies were rejected as unnecessary. Skipping ruff entirely was rejected because the constitution requires formatting and linting with it.

## Data Model Shape

- **Decision**: Add a separate `InventoryLine` model with a foreign key to `Inventory` (`related_name="lines"`).
- **Rationale**: The spec says each line belongs to exactly one inventory and requires per-inventory uniqueness, validation, and cascade behavior. A relational model supports database-enforced constraints and keeps `Inventory` extensible for future connected items.
- **Alternatives considered**: Storing lines as a JSON field on `Inventory` was rejected because it cannot enforce uniqueness or validation efficiently. A global line model with many-to-many linking was rejected because a line belongs to exactly one inventory.

## Line Name Length

- **Decision**: `name` is a required character field with a maximum of 100 characters.
- **Rationale**: The spec's edge cases require a maximum length but do not specify a value. Matching the existing `Inventory.title` limit of 100 keeps validation consistent across the API.
- **Alternatives considered**: An unlimited text field was rejected because it has no enforceable maximum. A 255-character limit was rejected as inconsistent with the existing inventory model.

## Price Representation

- **Decision**: Non-negative decimal amount with at most two decimal places.
- **Rationale**: FR-003 and the edge cases require non-negative prices with at most two decimals. Exact decimal handling avoids rounding errors that binary floating point would introduce.
- **Alternatives considered**: Floating point was rejected as imprecise. Integer cents were rejected because they would imply a fixed currency/formatting decision not requested by the spec.

## Slot Representation

- **Decision**: Positive whole number of slots, at least 1, stored in a field named `slots`.
- **Rationale**: The spec's Assumptions define `slot` as the number of standard inventory slots a line occupies, with no capacity tracking. This keeps the field informational as requested.
- **Alternatives considered**: A position label such as `A3` or a size category was rejected because the user confirmed the count interpretation during specification. Adding a capacity field to `Inventory` was rejected as out of scope.

## API Structure

- **Decision**: Nested endpoints under `/inventory/{inventory_pk}/lines/` and `/inventory/{inventory_pk}/lines/{line_pk}/`, implemented with explicit DRF paths on a `ModelViewSet`.
- **Rationale**: Nested paths make parent ownership explicit and keep the existing flat `/inventory/` routes stable. Explicit paths avoid adding a nested-router dependency.
- **Alternatives considered**: `drf-nested-routers` was rejected because it adds a dependency. A top-level `/lines/?inventory=...` endpoint was rejected because parent scoping is less explicit and easier to get wrong.

## Unauthorized and Missing Resources

- **Decision**: Authenticated customers receive a 404 response when the parent inventory or line is missing or belongs to someone else. Unauthenticated requests are handled by the existing DRF authentication/permission defaults.
- **Rationale**: FR-010 requires responding as though another customer's inventory does not exist, which also avoids leaking ownership information.
- **Alternatives considered**: Returning 403 for another customer's resource was rejected because it confirms the resource exists.

## Line Ordering

- **Decision**: Lines are ordered by creation time, newest first.
- **Rationale**: The existing `Inventory` model uses `-created_at` ordering; matching it gives deterministic, consistent list responses.
- **Alternatives considered**: Alphabetical ordering was rejected because the spec does not request it. Leaving ordering undefined was rejected because it produces non-deterministic responses.

## Validation and Error Format

- **Decision**: Use DRF field-level validation errors (`{"field": ["message"]}`). Serializers handle field validation; reusable ownership and duplicate-name helpers live in `inventory/services.py`.
- **Rationale**: This matches the existing `InventorySerializer` pattern and keeps views thin, as required by the constitution. It also preserves a consistent, unversioned API contract.
- **Alternatives considered**: A custom error envelope was rejected because it would change the established error format. Putting validation in views was rejected by the thin-views principle.

## Migration Strategy

- **Decision**: Generate one new additive migration (expected `0003_inventoryline.py`) with `python manage.py makemigrations inventory`, then review it. It creates the `InventoryLine` table and its uniqueness constraint.
- **Rationale**: The Safe Migrations principle forbids editing applied migrations and requires generated, reviewed migrations. No destructive changes are needed.
- **Alternatives considered**: Editing `0001_initial.py` or `0002_...` was rejected. Hand-writing a migration was rejected in favor of Django-generated output.

## Verification Approach

- **Decision**: Manual end-to-end verification documented in `quickstart.md`, plus `ruff format` and `ruff check`; no automated test framework.
- **Rationale**: The constitution states automated tests are out of scope for now, but requires ruff for formatting and linting.
- **Alternatives considered**: Adding pytest or a test suite was rejected because it would introduce new dependencies and work beyond this feature.

## Performance and Scale

- **Decision**: No numeric latency, throughput, or volume targets are added. Verification uses normal interactive expectations and the manual scenarios in `quickstart.md`.
- **Rationale**: The spec contains no performance success criteria; inventing an arbitrary SLO would create an untestable requirement. Scope is limited to customer-owned inventories with no pagination or capacity limits.
- **Alternatives considered**: Adding an invented p95 latency target or scale limit was rejected as unsupported by the specification.

All initial unknowns are resolved; no `NEEDS CLARIFICATION` markers remain.
