# Implementation Plan: Inventory Management

**Branch**: `001-inventory-crud` | **Date**: 2026-11-28 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-inventory-crud/spec.md`

## Summary

Extend the existing `inventory` app so customers manage their own inventories through a session-authenticated REST API. The current code has an `Inventory` model (title, description) and an unauthenticated list/create view that returns every customer's data. The work is: add ownership and timestamps to the model, make the description optional, enforce case-insensitive title uniqueness per customer, replace the view with a full CRUD viewset scoped to the requesting user, and require authentication.

## Technical Context

**Language/Version**: Python

**Primary Dependencies**: Django, Django REST Framework (already installed)

**Storage**: PostgreSQL

**Testing**: None for now, per the constitution

**Target Platform**: Linux server

**Project Type**: web-service (API only)

**Performance Goals**: No specific targets

**Constraints**: Session authentication, no API versioning, no new dependencies, default Django `User` model

**Scale/Scope**: Small; one model, five endpoints

## Constitution Check

- **I. Simplicity First**: Pass. One model, one viewset, no extra layers.
- **II. Thin Views, Logic in Services**: Pass. The view only handles the request. Validation lives in the serializer and the database constraint. No service module is needed for plain CRUD.
- **III. Stable API Contract**: Pass. Serializer fields are listed explicitly. The list and create endpoints keep their current URL, so existing clients keep working except for the new authentication requirement.
- **IV. Customer Data Isolation**: Pass once implemented. Today it fails: the current view returns all inventories to anyone. The plan adds authentication and per-user queryset scoping.
- **V. Safe Migrations**: Pass. One new generated migration, reviewed before committing. No existing migration is edited.
- **Technical Constraints**: Pass. PostgreSQL, DRF, no tests, no new dependencies.

No violations, so there is no Complexity Tracking section.

## Design

**Model `Inventory`** (`inventory/models.py`), changes only:

- Add `owner`: foreign key to `settings.AUTH_USER_MODEL`, `on_delete=CASCADE`
- Add `created_at`: `DateTimeField(auto_now_add=True)`
- Add `updated_at`: `DateTimeField(auto_now=True)`
- Change `description` to `TextField(blank=True)` so it is optional and may be empty. It has no length limit.
- Keep `title` (max length 100) and `__str__` as they are
- Add Meta: default ordering `-created_at`, and `UniqueConstraint(Lower("title"), "owner", name=...)` for case-insensitive uniqueness per customer

**Migration** (generated with `makemigrations`):

- Delete the existing test rows first. The table then has no data to migrate and no duplicate titles to resolve.
- `makemigrations` will prompt for a one-off default for the new non-null `owner` and timestamp fields. With an empty table, any value works.
- Review the generated file before committing. Do not edit existing migrations.

**Serializer** (`inventory/serializers.py`)

- Replace `fields = "__all__"` with `id`, `title`, `description`, `created_at`, `updated_at`. This keeps `owner` out of the payload, so clients cannot set or see it.
- Make `created_at` and `updated_at` read-only.
- `validate_title` rejects blank titles and case-insensitive duplicates among the requesting user's other inventories, excluding the instance being updated. DRF does not check functional constraints automatically, so this check is needed to return a clear error instead of a database error.

**Views** (`inventory/views.py`)

- Replace `InventoryView` (an `APIView`) with `InventoryViewSet(ModelViewSet)`
- Authentication is required, using session authentication
- `get_queryset` returns only the requesting user's inventories
- `perform_create` sets `owner=request.user`

**URLs** (`inventory/urls.py`)

- Replace the single `path` with a `SimpleRouter` registered at the empty prefix. Use `SimpleRouter`, not `DefaultRouter`, because `DefaultRouter` adds an API root view that would clash with the list endpoint at `""`.
- Resulting endpoints, relative to wherever the project mounts this app:
  - `GET` and `POST` at the list path (unchanged)
  - `GET`, `PUT`, `PATCH`, `DELETE` at `<id>/` (new). `DELETE` removes permanently.

**Settings** (`config/settings.py`)

- `inventory` and `rest_framework` are already in `INSTALLED_APPS`, and the CSRF middleware is already enabled.
- Add a `REST_FRAMEWORK` block, which does not exist yet:

```python
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}
```

- Session authentication requires a CSRF token on write requests. For manual testing, log in through the Django admin in the same browser (requires a superuser).
