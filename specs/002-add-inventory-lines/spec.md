# Feature Specification: Inventory Lines

**Feature Branch**: `002-add-inventory-lines`

**Created**: 2026-11-29

**Status**: Implemented

**Input**: User description: "Add inventory lines to each inventory. They should have a name, description, price, and slot so that users can know the space that it takes in the inventory"

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.

  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - Add and View Inventory Lines (Priority: P1)

A customer adds individual lines to an inventory they own. Each line records what the item is (name and description), what it costs (price), and how much room it occupies (slots). The customer can then view the lines within that inventory and see all four details together.

**Why this priority**: This is the core value of the feature. Without creating and seeing lines with their space requirement, customers cannot use inventories to track what they hold or how much space it takes.

**Independent Test**: Create a line with a name, description, price, and slot count in an inventory, then view that inventory and confirm the line appears with all four details. This alone delivers a usable inventory.

**Acceptance Scenarios**:

1. **Given** an authenticated customer who owns an inventory, **When** they add a line with a name, description, price, and positive slot count, **Then** the line is created and returned with all four details.
2. **Given** an inventory containing several lines, **When** the owner views that inventory, **Then** every line is shown with its name, description, price, and slot count.
3. **Given** the owner of an inventory, **When** they view a specific line in it, **Then** they see that line's name, description, price, and slot count.
4. **Given** a line with the same name already exists in the inventory, **When** the owner adds another line with that name, **Then** the request is rejected with a clear validation error and no line is created.
5. **Given** a customer viewing another customer's inventory, **When** they try to view or add lines in it, **Then** the system responds as though the inventory does not exist and nothing is changed.

---

### User Story 2 - Update and Remove Inventory Lines (Priority: P2)

A customer corrects a line's details or removes a line that is no longer held. Changes are visible immediately in the inventory, and removing a line does not affect the inventory or its other lines.

**Why this priority**: Line details such as price and space requirement change over time, so customers must be able to keep their inventory accurate; this builds directly on the ability to create lines.

**Independent Test**: Change a line's price and slot count and confirm the new values appear when viewing the inventory. Then remove the line and confirm it no longer appears while the inventory and its other lines remain.

**Acceptance Scenarios**:

1. **Given** a customer's own line, **When** they change its name, description, price, or slot count to valid values, **Then** the changes are saved and shown when the inventory is viewed.
2. **Given** a customer's own line, **When** they remove it, **Then** it no longer appears in the inventory and the inventory itself remains.
3. **Given** a customer renaming a line to match another line in the same inventory, **When** they save the change, **Then** the request is rejected with a clear validation error and neither line is changed.
4. **Given** an invalid price (negative or more than two decimal places) or an invalid slot count (zero, negative, or fractional), **When** a customer creates or updates a line, **Then** the request is rejected with a clear validation error and no invalid value is stored.
5. **Given** a line in another customer's inventory, **When** a customer tries to update or remove it, **Then** the system responds as though it does not exist and nothing is changed.

---

### Edge Cases

- What happens when the name is missing, empty, or only whitespace? The request is rejected with a clear validation error.
- What happens when the name exceeds the maximum length? The request is rejected with a clear validation error.
- What happens when the description is missing or empty? The request is accepted and the line is stored without a description.
- What happens when the price is zero? The request is accepted; only negative prices are rejected.
- What happens when the slot count is very large? The request is accepted; no inventory capacity limit is defined in this feature.
- What happens when two different inventories contain lines with the same name? This is allowed; names are unique only within one inventory.
- What happens when the inventory itself is removed? Its lines are removed with it and cannot be viewed separately.
- What happens when an unauthenticated customer requests any line operation? The request is rejected.
- What happens when the inventory or the line does not exist? The system returns a not-found response.
- What happens when a customer accesses lines of an inventory they do not own? The system behaves as if the inventory does not exist, without revealing that it belongs to someone else.

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

- **FR-001**: System MUST allow an authenticated customer to add a line to an inventory they own, providing a name, an optional description, a price, and a slot count.
- **FR-002**: System MUST store each line in exactly one inventory and MUST NOT allow a line to be added to an inventory the customer does not own.
- **FR-003**: System MUST require a non-empty name, a non-negative price with at most two decimal places, and a whole-number slot count of at least one; the description MUST be optional.
- **FR-004**: System MUST enforce unique line names within each inventory, ignoring letter case, while allowing the same name in different inventories.
- **FR-005**: System MUST allow the owner to list all lines in one of their inventories.
- **FR-006**: System MUST allow the owner to view a single line within one of their inventories.
- **FR-007**: System MUST allow the owner to change any or all of a line's name, description, price, and slot count, applying the same validation rules as creation.
- **FR-008**: System MUST allow the owner to remove a line from an inventory without removing the inventory or its other lines.
- **FR-009**: System MUST include each inventory's lines, with their name, description, price, and slot count, when the inventory is viewed.
- **FR-010**: System MUST prevent customers from viewing, creating, updating, or removing lines in inventories they do not own, responding as if the inventory does not exist.
- **FR-011**: System MUST remove all of an inventory's lines when that inventory is removed.
- **FR-012**: System MUST return clear, consistent validation errors for every rejected line operation.
- **FR-013**: System MUST require authentication for every line operation, reusing the existing customer authentication.

### Key Entities *(include if feature involves data)*

- **Inventory Line**: An item recorded in an inventory. Attributes: name (unique per inventory, ignoring case), description (optional), price (non-negative, at most two decimal places), slots (whole number of inventory slots occupied, at least one), creation time, last update time. Each line belongs to exactly one inventory.
- **Inventory**: An existing named collection owned by one customer. It now holds zero or more inventory lines; its existing title and description behavior is unchanged.
- **Customer**: The authenticated user who owns inventories and, through them, the inventory lines.

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: A customer can record a new line with all four details (name, description, price, and slots) in a single action.
- **SC-002**: One hundred percent of inventory views show all four details for each line without additional navigation, verified across a sample of at least 20 inventories.
- **SC-003**: In a review of all line operations, zero lines belonging to another customer can be viewed, changed, or removed.
- **SC-004**: One hundred percent of invalid submissions (missing name, duplicate name, negative price, excessive price precision, invalid slot count) are rejected with a clear, consistent message and leave no stored change.
- **SC-005**: After removing an inventory, zero of its lines remain accessible.

## Assumptions

- "Slot" is interpreted as the number of standard inventory slots a line occupies: a positive whole number. Inventories have no defined capacity in this feature, so no over-capacity validation is performed.
- Price is a non-negative decimal amount with at most two decimal places; currency selection and conversion are out of scope.
- Description is optional and may be empty.
- Line names are unique within an inventory, ignoring letter case, and may repeat across different inventories.
- Lines are accessed through their parent inventory. A standalone list of lines across all inventories, as well as search, filtering, sorting, and pagination of lines, is out of scope.
- Existing customer authentication and ownership rules are reused unchanged.
- Removing a permanently deleted inventory also removes its lines; recovering removed lines is out of scope.
- The existing inventory contract (title and description) is preserved, with lines added as additional information.
- Automated tests and new dependencies are out of scope, per the project constitution.
