# Feature Specification: Inventory Management

**Feature Branch**: `001-inventory-crud`

**Created**: 2026-11-28

**Status**: Implemented

**Input**: User description: "An API that lets customers manage their inventories. Each inventory has a title and a description."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create and View Inventories (Priority: P1)

A customer creates an inventory with a title and description, and can view a list of their inventories and the details of a single inventory.

**Why this priority**: Creating and viewing inventories is the core value of the product. Nothing else works without it.

**Independent Test**: Create an inventory, then confirm it appears in the customer's list and its details can be retrieved.

**Acceptance Scenarios**:

1. **Given** an authenticated customer, **When** they submit a title and description, **Then** a new inventory is created and returned.
2. **Given** a customer with several inventories, **When** they request their list, **Then** they see only their own inventories, ordered by creation date.
3. **Given** a customer, **When** they request an inventory that belongs to another customer, **Then** the system responds as if it does not exist.
4. **Given** a customer who already has an inventory with a given title, **When** they create another with the same title, **Then** the request is rejected with a clear validation error.

---

### User Story 2 - Update and Delete Inventories (Priority: P2)

A customer edits the title or description of an inventory, or deletes an inventory they no longer need.

**Why this priority**: Customers need to correct and clean up their data, but this comes after they can create and view it.

**Independent Test**: Update an existing inventory and confirm the change is visible. Delete it and confirm it no longer appears.

**Acceptance Scenarios**:

1. **Given** a customer's own inventory, **When** they change its title or description, **Then** the changes are saved and returned.
2. **Given** a customer's own inventory, **When** they delete it, **Then** it no longer appears in their list.
3. **Given** another customer's inventory, **When** a customer tries to update or delete it, **Then** the request is rejected and nothing changes.
4. **Given** a customer with two inventories, **When** they rename one to the title of the other, **Then** the request is rejected with a clear validation error.

---

### Edge Cases

- What happens when the title is missing or empty? The request is rejected with a clear validation error.
- What happens when the description is missing or empty? The request is accepted.
- What happens when the title exceeds the maximum length? The request is rejected with a clear validation error.
- What happens when an unauthenticated request is made? It is rejected.
- What happens when a customer requests an inventory that does not exist? The system returns a not-found response.
- What happens when two different customers use the same title? This is allowed, because titles are unique only per customer.

## Requirements _(mandatory)_

### Functional Requirements

- **FR-001**: System MUST allow an authenticated customer to create an inventory with a title and an optional description.
- **FR-002**: System MUST allow a customer to list their own inventories, ordered by creation date.
- **FR-003**: System MUST allow a customer to retrieve a single inventory they own.
- **FR-004**: System MUST allow a customer to update the title and description of an inventory they own.
- **FR-005**: System MUST allow a customer to delete an inventory they own.
- **FR-006**: System MUST prevent customers from accessing, modifying, or deleting inventories they do not own.
- **FR-007**: System MUST require a non-empty title, allow an empty description, and validate the maximum length of the title.
- **FR-008**: System MUST authenticate customers using session authentication.
- **FR-009**: System MUST ensure a customer cannot have two inventories with the same title.

### Key Entities _(include if feature involves data)_

- **Inventory**: A named collection owned by one customer. Attributes: title (unique per customer), description (optional), owner, creation time, last update time. Inventory items are expected to be linked to it in a future feature.
- **Customer**: The user who owns inventories. One customer can own many inventories.

## Success Criteria _(mandatory)_

### Measurable Outcomes

- **SC-001**: A customer can create an inventory in a single request.
- **SC-002**: A customer never sees or changes another customer's inventories.
- **SC-003**: Invalid input, including duplicate titles, always produces a clear, consistent error message.
- **SC-004**: A customer's inventory list always appears in creation-date order.

## Assumptions

- Each inventory belongs to exactly one customer; sharing between customers is out of scope.
- Inventory items are out of scope for this feature and will be added later.
- Deleting an inventory permanently removes it (no soft delete or recovery).
- An existing user model is used for customers; customer registration and login are out of scope beyond using session authentication.
- The list is ordered by creation date, newest first. Pagination and search are out of scope for now.
- Title uniqueness is checked per customer, ignoring letter case.
- The API is not versioned and automated tests are out of scope, per the constitution.
