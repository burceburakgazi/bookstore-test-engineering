
# State Transition Testing

## 1. Objective

State Transition Testing verifies that application
behavior depends correctly on the current order state
and the requested operation.

Both valid and invalid transitions are tested, including
their effects on inventory and stored order records.

## 2. State Definitions

| State | Description |
|---|---|
| ABSENT | No order exists with the requested identifier. |
| PLACED | The order has been created and stock has been reserved. |
| SHIPPED | The order has been shipped and is in a terminal state. |
| CANCELLED | The order has been cancelled and reserved stock has been restored. |

ABSENT is a conceptual condition used for test modeling.
It is not a status stored by the implementation.

## 3. Events

| Event | Description |
|---|---|
| place() | Create an order with the given order ID. |
| ship() | Ship an existing order. |
| cancel() | Cancel an existing order. |

## 4. Complete State Transition Table

Each operation refers to the same order ID.

For an ABSENT order, place() assumes all other input
validation requirements are satisfied.

| Current state | place() | ship() | cancel() |
|---|---|---|---|
| ABSENT | PLACED | KeyError | KeyError |
| PLACED | ValueError | SHIPPED | CANCELLED |
| SHIPPED | ValueError | ValueError | ValueError |
| CANCELLED | ValueError | ValueError | ValueError |

Any duplicate order ID must be rejected regardless
of the existing order's status.

## 5. Detailed Transition Test Design

| ID | Initial state | Event | Expected outcome | Final state | Inventory effect |
|---|---|---|---|---|---|
| ST-01 | ABSENT | place | Success | PLACED | Decrease by quantity |
| ST-02 | ABSENT | ship | KeyError | ABSENT | Unchanged |
| ST-03 | ABSENT | cancel | KeyError | ABSENT | Unchanged |
| ST-04 | PLACED | place | ValueError | PLACED | Unchanged |
| ST-05 | PLACED | ship | Success | SHIPPED | Unchanged |
| ST-06 | PLACED | cancel | Success | CANCELLED | Restore quantity |
| ST-07 | SHIPPED | place | ValueError | SHIPPED | Unchanged |
| ST-08 | SHIPPED | ship | ValueError | SHIPPED | Unchanged |
| ST-09 | SHIPPED | cancel | ValueError | SHIPPED | Unchanged |
| ST-10 | CANCELLED | place | ValueError | CANCELLED | Unchanged |
| ST-11 | CANCELLED | ship | ValueError | CANCELLED | Unchanged |
| ST-12 | CANCELLED | cancel | ValueError | CANCELLED | Unchanged |

## 6. Invalid Placement

When an ABSENT order fails input validation, the expected
result is ValueError.

The order must remain ABSENT, and neither inventory
nor existing order records may change.

Invalid placement inputs are covered separately by
Equivalence Partitioning and Boundary Value Analysis.

## 7. Transition Sequences

### Sequence SQ-01: Successful Shipping

ABSENT -> PLACED -> SHIPPED

Initial stock: 5
Ordered quantity: 2
Stock after placement: 3
Stock after shipping: 3
Final status: SHIPPED

### Sequence SQ-02: Successful Cancellation

ABSENT -> PLACED -> CANCELLED

Initial stock: 5
Ordered quantity: 2
Stock after placement: 3
Stock after cancellation: 5
Final status: CANCELLED

### Sequence SQ-03: Repeated Cancellation

ABSENT -> PLACED -> CANCELLED -> cancel()

Expected exception: ValueError
Expected final stock: 5
Expected final status: CANCELLED

The reserved stock must not be restored more than once.

### Sequence SQ-04: Cancellation After Shipping

ABSENT -> PLACED -> SHIPPED -> cancel()

Expected exception: ValueError
Expected final stock: 3
Expected final status: SHIPPED

Shipping is terminal and cancellation must not restore
inventory after shipping.

### Sequence SQ-05: Shipping After Cancellation

ABSENT -> PLACED -> CANCELLED -> ship()

Expected exception: ValueError
Expected final stock: 5
Expected final status: CANCELLED

### Sequence SQ-06: Repeated Shipping

ABSENT -> PLACED -> SHIPPED -> ship()

Expected exception: ValueError
Expected final stock: 3
Expected final status: SHIPPED

## 8. Inventory Integrity

Every invalid transition must verify:

- The expected exception type is raised.
- Inventory remains unchanged.
- All stored order records remain unchanged.
- No unintended order record is created.

Successful transitions must verify the exact expected
status and inventory values.

## 9. Test Isolation

Each test creates an independent Bookstore instance
or uses a function-scoped pytest fixture.

No test depends on the execution order or the state
produced by another test.

Mutable order records are copied before invalid operations
when verifying that no side effects occur.

## 10. Requirements Mapping

| Transition IDs | Requirements |
|---|---|
| ST-01 | IN-01, IN-09, IN-10, IN-11 |
| ST-02 | LC-11 |
| ST-03 | LC-12 |
| ST-04, ST-07, ST-10 | IN-01, IN-07, IN-08 |
| ST-05 | LC-01, LC-02, LC-03 |
| ST-06 | LC-04, LC-05, LC-06 |
| ST-08, ST-09 | LC-07, LC-09, LC-10 |
| ST-11, ST-12 | LC-08, LC-09, LC-10 |
| SQ-03 | LC-06, LC-08, LC-09, LC-10 |

## 11. Design Summary

| Category | Count |
|---|---:|
| Stored order states | 3 |
| Conceptual absent condition | 1 |
| Operations | 3 |
| State-operation combinations | 12 |
| Valid combinations | 3 |
| Invalid combinations | 9 |
| Additional transition sequences | 6 |

The state transition model is derived from the
authoritative functional specification, not from
the supplied implementation.
