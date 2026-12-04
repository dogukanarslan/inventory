# Feature Specification: Products Linked to Inventory Lines

**Feature Branch**: `003-product-linked-inventory-lines`

**Created**: 2026-11-30

**Status**: Implemented

**Input**: User description: "Add a products table that connects inventory lines with products. Don't store name, price, slot, and other product related fields in inventory lines. store them in products and connect those products to lines"

## Clarifications

### Session 2026-11-30

- Q: Should products be private to each customer or form a shared catalog? → A: Shared global catalog.
- Q: How should an inventory line be connected to a product? → A: Reference existing products only.
- Q: What should an inventory line represent? → A: One occurrence, duplicates allowed.
- Q: Should pre-existing inventory lines be migrated into products? → A: No migration; existing line data can be discarded.
- Q: Can a customer change which product an existing inventory line points to? → A: No; remove the line and add a new one instead.
- Q: Where should administrators create, change, and remove catalog products? → A: The existing admin site only; the customer API is read-only for products.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Browse the Shared Product Catalog (Priority: P1)

A customer browses a catalog of products that is common to all customers. Each product carries the item's name, optional description, price, and how many inventory slots it occupies. Customers can view the full catalog and the details of any product, and cannot change it.

**Why this priority**: The catalog is the foundation of the feature. Before any inventory line can point to a product, customers must be able to see which products exist and what each one's details are.

**Independent Test**: With products present in the catalog, an authenticated customer lists them and views a single product, confirming its name, description, price, and slot count are shown.

**Acceptance Scenarios**:

1. **Given** an authenticated customer, **When** they list products, **Then** they see the shared catalog with each product's name, description, price, and slot count.
2. **Given** an authenticated customer, **When** they view a single product in the catalog, **Then** they see that product's name, description, price, and slot count.
3. **Given** a customer who is not an administrator, **When** they try to create, change, or remove a catalog product, **Then** the request is rejected and the catalog is unchanged.
4. **Given** an unauthenticated visitor, **When** they request any catalog information, **Then** the request is rejected.

---

### User Story 2 - Maintain the Shared Product Catalog (Priority: P2)

An administrator adds products to the shared catalog, corrects their details, and removes products that are no longer offered. Because the catalog is shared, these changes become visible to every customer.

**Why this priority**: The catalog must be populated and kept accurate for customers to use it. It is separate from browsing because it serves a different actor, but without it the catalog is empty.

**Independent Test**: As an administrator, create a product, change its price, then remove a product that no line references, confirming each change is reflected in the catalog.

**Acceptance Scenarios**:

1. **Given** an administrator, **When** they add a product with a name, description, price, and positive slot count, **Then** the product becomes visible to all customers.
2. **Given** an administrator, **When** they change a product's name, description, price, or slot count, **Then** the new details are shown for that product everywhere it appears.
3. **Given** an administrator, **When** they remove a product that no inventory line references, **Then** it no longer appears in the catalog.
4. **Given** a non-administrator customer, **When** they attempt any catalog maintenance action, **Then** the request is rejected and nothing changes.

---

### User Story 3 - Attach Products to Inventory Lines (Priority: P3)

A customer adds a line to one of their inventories by choosing an existing product from the shared catalog. The line connects the inventory to the product, and viewing the inventory shows each line together with that product's name, description, price, and slot count. The same product may appear on more than one line of the same inventory.

**Why this priority**: This delivers the actual inventory value — knowing what a given inventory holds — and depends on the catalog from Stories 1 and 2.

**Independent Test**: Create a product, add a line to an inventory that references it, then view the inventory and confirm the line appears with the product's details.

**Acceptance Scenarios**:

1. **Given** an inventory the customer owns and a product in the shared catalog, **When** they add a line referencing that product, **Then** the line is created and returned with the product's details.
2. **Given** an inventory with several lines, **When** the owner views the inventory, **Then** every line shows the name, description, price, and slot count of its linked product.
3. **Given** a line linked to a product, **When** an administrator changes that product's details, **Then** the line reflects the updated details the next time the inventory is viewed.
4. **Given** a product reference that does not exist in the catalog, **When** a customer tries to add a line referencing it, **Then** the request is rejected and no line is created.
5. **Given** an inventory belonging to another customer, **When** a customer tries to view or add lines in it, **Then** the system responds as though the inventory does not exist and nothing is changed.
6. **Given** an inventory that already has a line for a product, **When** the owner adds another line for the same product, **Then** the second line is accepted.
7. **Given** a line in an inventory, **When** the owner tries to change which product it points to, **Then** the change is rejected, and the customer must remove the line and add a new one to use a different product.

---

### User Story 4 - Remove Products Without Corrupting Inventories (Priority: P4)

An administrator attempts to remove a catalog product that is still used by inventory lines and receives a clear outcome. No customer's inventory is ever left pointing at a missing product.

**Why this priority**: Because one product is now shared across many customers' lines, removal is a cross-customer hazard. Handling it correctly protects every customer's inventory data. It is lower priority because the catalog and line linking already deliver value on their own.

**Independent Test**: Create a product, reference it from a line, attempt to remove the product, and confirm the removal is refused with a clear message while the inventory remains viewable and consistent.

**Acceptance Scenarios**:

1. **Given** a product referenced by one or more inventory lines, **When** an administrator attempts to remove it, **Then** the removal is refused with a clear message and the product remains in the catalog.
2. **Given** a product not referenced by any line, **When** an administrator removes it, **Then** it is removed without affecting any inventory.
3. **Given** an inventory that contains lines, **When** the owner views it, **Then** no line is left pointing at a missing product.

---

### Edge Cases

- What happens when a product name is missing, empty, or only whitespace? The request is rejected with a clear validation error.
- What happens when a product name exceeds 100 characters? The request is rejected with a clear validation error.
- What happens when a product description is missing or empty? The request is accepted and the product is stored without a description.
- What happens when a product price is zero? The request is accepted; only negative prices are rejected.
- What happens when a product price has more than two decimal places? The request is rejected with a clear validation error.
- What happens when a product slot count is zero, negative, or fractional? The request is rejected with a clear validation error.
- What happens when two catalog products have the same name? This is allowed; catalog entries are identified by their own identifier, not by name (see Assumptions).
- What happens when the same product is referenced by lines in multiple inventories, or by several lines in one inventory? This is allowed and expected; each line shows the product's current details.
- What happens when an inventory is removed while its lines reference products? Its lines are removed with it; the referenced products remain in the catalog.
- What happens when a customer references a product that is not in the catalog? The request is rejected with a clear validation error and no line is created.
- What happens when a customer tries to change the product on an existing line? The request is rejected; to use a different product, the customer removes the line and adds a new one.
- What happens when an unauthenticated visitor requests any product or line operation? The request is rejected.
- What happens to inventory lines that existed before this feature? They are discarded; the feature starts with an empty catalog and no lines, and no migration is performed.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a product entity holding the item details that were previously stored on inventory lines: name, optional description, price, and slot count.
- **FR-002**: System MUST maintain one shared product catalog used by all customers, rather than separate per-customer product sets.
- **FR-003**: System MUST allow only administrators to create, change, or remove catalog products; customer-facing product access MUST be read-only.
- **FR-004**: System MUST allow any authenticated customer to list and view products in the shared catalog.
- **FR-005**: System MUST validate catalog products with a non-empty name, an optional description, a non-negative price with at most two decimal places, and a whole-number slot count of at least one; the same rules MUST apply to changes.
- **FR-006**: System MUST stop storing product details (name, description, price, slot count) on inventory lines; a line MUST obtain these details from its connected product.
- **FR-007**: System MUST allow a customer to add a line to an inventory they own by connecting it to a product that exists in the shared catalog, and MUST reject connections to a product that does not exist.
- **FR-008**: System MUST include, for every line in an inventory, the name, description, price, and slot count of the line's connected product when the inventory is viewed.
- **FR-009**: Each inventory line MUST represent a single occurrence of a product. Lines MUST NOT store a quantity, and the same product MAY be referenced by more than one line in the same inventory.
- **FR-010**: System MUST allow a customer to remove a line from an inventory they own without removing the inventory, the product, or the inventory's other lines.
- **FR-011**: System MUST keep inventory lines and products consistent when either is changed or removed, and MUST never expose a line that points to a missing product.
- **FR-012**: System MUST allow catalog products to share a name; products are distinguished by their own identifier, not by name.
- **FR-013**: System MUST refuse to remove a catalog product that is still referenced by any inventory line, returning a clear message stating that the product is in use; removal MUST be permitted once no line references it.
- **FR-014**: System MUST NOT migrate pre-existing inventory lines into products; existing line data MAY be discarded when the feature is introduced.
- **FR-015**: System MUST prevent customers from viewing, creating, changing, or removing inventory lines in inventories they do not own, responding as if the inventory does not exist.
- **FR-016**: System MUST require authentication for every product and line operation, reusing the existing customer authentication.
- **FR-017**: System MUST return clear, consistent validation errors for every rejected product or line operation.
- **FR-018**: System MUST NOT allow an existing inventory line's product to be changed; to use a different product, a customer MUST remove the line and add a new one.

### Key Entities *(include if feature involves data)*

- **Product**: A reusable, globally shared item definition. Attributes: name, optional description, price (non-negative, at most two decimal places), slots (whole number of inventory slots occupied, at least one), creation time, last update time. Maintained by administrators; readable by all authenticated customers. Names need not be unique.
- **Inventory Line**: A record that one occurrence of a product is present in an inventory. Holds its connection to exactly one inventory and exactly one product, plus its own creation and update times. It no longer stores name, description, price, slot count, or quantity. Multiple lines may reference the same product, including within one inventory.
- **Inventory**: An existing named collection owned by one customer. It now holds zero or more lines, each connecting it to a product; its existing title and description behavior is unchanged.
- **Customer**: The authenticated user who owns inventories and, through them, inventory lines. Customers can read the shared catalog but cannot maintain it.
- **Administrator**: The user role permitted to maintain the shared product catalog.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A product defined once in the shared catalog can be referenced from lines in two or more customers' inventories without re-entering its details.
- **SC-002**: One hundred percent of inventory views show each line's product name, description, price, and slot count without additional navigation, verified across a sample of at least 20 inventories.
- **SC-003**: One hundred percent of catalog product updates are reflected on every line that references that product on the next inventory view.
- **SC-004**: In a review of all catalog and line operations, zero non-administrator attempts to change the catalog succeed, and zero lines in another customer's inventory can be viewed, changed, or removed.
- **SC-005**: One hundred percent of invalid submissions (missing name, invalid price, invalid slot count, non-existent product, in-use product removal) are rejected with a clear, consistent message and leave no stored change.
- **SC-006**: In a review of catalog product removals, zero inventories are left with a line pointing at a missing product.

## Assumptions

- Product details moved off inventory lines are exactly name, description, price, and slot count; the validation rules that applied to lines continue to apply, now to catalog products. A product name is at most 100 characters and its description is optional and unbounded, matching the former line fields.
- "Administrator" means the project's existing privileged/staff user role; introducing a new role or permission model is out of scope. Catalog maintenance is performed through the project's existing admin site, which already serves the staff-only administration surface.
- Product names are not unique in the shared catalog, because the same name may legitimately describe different variants; products are identified by their own identifier.
- Existing customer authentication and inventory behavior (title and description) are reused unchanged.
- Inventory lines continue to be accessed through their parent inventory; a standalone cross-inventory line listing is out of scope.
- No migration of existing inventory line data is performed. Pre-existing lines are discarded when the feature is introduced, and the catalog and line data start empty. This destructive reset is explicitly approved for this project, so the safe-migration principle does not require preserving the old lines.
- Removing a product is refused (not cascaded) while any line references it, because the catalog is shared and cascading would silently alter other customers' inventories.
- Automated tests and new dependencies are out of scope, per the project constitution.
