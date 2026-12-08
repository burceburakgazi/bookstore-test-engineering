
# Defect Discovery and Reporting

## 1. Overview

The expanded specification-based test suite was executed
against the original Online Bookstore implementation.

The original application was preserved in Git under
the baseline-original tag (commit 9fbfe2b).

## 2. Initial Defect Discovery Results

| Metric | Result |
|---|---:|
| Executed test cases | 128 |
| Passed test cases | 124 |
| Failed test cases | 4 |
| Confirmed application defects | 3 |
| Test pass rate | 96.875% |
| Test failure rate | 3.125% |
| Execution time | 0.35 seconds |
| Statement coverage | 100% |
| Branch coverage | 100% |

Four failing test cases revealed three distinct defects.

Two failures were caused by the same inventory boundary
condition and are therefore classified as one defect.

## 3. Severity and Priority Classification

Severity represents the impact of a defect on the
correctness and reliability of the application.

Priority represents the urgency of its correction.

The classifications in this document are engineering
assessments based on the functional specification and
potential business impact.

---

## 4. BUG-001 - Incorrect Premium Discount Threshold

### Defect Information

| Field | Value |
|---|---|
| Defect ID | BUG-001 |
| Component | Pricing |
| Source file | bookstore/pricing.py |
| Function | discount_rate() |
| Original line | 4 |
| Severity | Major |
| Priority | High |
| Requirement | PR-03 |
| Test technique | Boundary Value Analysis |
| Status | Confirmed - Pending correction |

### Description

Premium customers with a subtotal of exactly 10000 cents
incorrectly receive a 10% discount instead of the required
15% discount.

### Reproduction Steps

1. Set the subtotal to 10000 cents.
2. Set premium to True.
3. Set coupon to False.
4. Invoke discount_rate().
5. Compare the returned rate with the specified rate.

### Reproducing Test

tests/test_discount.py::test_premium_discount_threshold[BVA-05]

### Expected and Actual Results

| Property | Expected | Actual |
|---|---|---|
| Discount rate | 15% | 10% |
| Test result | PASS | FAIL |

The observed assertion failure was:

    assert 10 == 15

### Root Cause Analysis

The implementation uses an exclusive greater-than
comparison:

    if premium and subtotal > 10000:

The functional requirement defines an inclusive threshold.

Therefore, exactly 10000 cents is incorrectly assigned
to the lower premium discount category.

### Business Impact

Eligible premium customers receive a smaller discount
than specified.

At the affected boundary, the discount difference is
500 cents.

The defect may result in incorrect charges and
inconsistent pricing behavior.

### Proposed Correction

Replace the exclusive comparison with an inclusive
comparison:

    if premium and subtotal >= 10000:

### Evidence

- evidence/defect_detection/expanded_suite_original.txt
- evidence/defect_detection/BUG001_reproduction.txt
- evidence/screenshots/defects/SS12_BUG001_Reproduction.png

### Regression Verification

Correction commit: PENDING

Regression test result: PENDING

---

## 5. BUG-002 - Exact-Stock Order Rejection

### Defect Information

| Field | Value |
|---|---|
| Defect ID | BUG-002 |
| Component | Inventory |
| Source file | bookstore/orders.py |
| Function | Bookstore.place() |
| Original lines | 14-15 |
| Severity | Major |
| Priority | High |
| Requirement | IN-06 |
| Test technique | Boundary Value Analysis |
| Status | Confirmed - Pending correction |

### Description

The application rejects valid orders when the requested
quantity is exactly equal to the available inventory.

The authoritative requirement explicitly permits
ordering the entire available stock.

### Reproduction Steps

Scenario A:

1. Initialize a bookstore with five units of SKU A.
2. Place an order for five units.
3. Use a valid positive unit price and a unique order ID.
4. Observe the resulting behavior.

Scenario B:

1. Initialize a bookstore with one unit of SKU A.
2. Place an order for one unit.
3. Observe the resulting behavior.

### Reproducing Tests

- tests/test_inventory.py::test_valid_order_quantities[BVA-20]
- tests/test_inventory.py::test_order_from_single_unit_stock

### Expected and Actual Results

| Scenario | Stock | Quantity | Expected | Actual |
|---|---:|---:|---|---|
| BVA-20 | 5 | 5 | Accepted | ValueError |
| BVA-23 | 1 | 1 | Accepted | ValueError |

The observed exception was:

    ValueError: insufficient stock

For both scenarios, the expected remaining inventory
after successful placement is zero.

### Root Cause Analysis

The implementation incorrectly uses:

    if quantity >= self.stock[sku]:

This condition rejects both excessive quantities and
quantities equal to the available inventory.

Only quantities greater than the available inventory
should be rejected by this condition.

### Business Impact

Customers cannot purchase the last available units
of a product.

A product with exactly one unit remaining cannot be
purchased through a valid positive-quantity order.

The defect prevents legitimate transactions and may
result in lost sales.

### Proposed Correction

Replace the condition with:

    if quantity > self.stock[sku]:

### Evidence

- evidence/defect_detection/expanded_suite_original.txt
- evidence/defect_detection/BUG002_reproduction.txt
- evidence/screenshots/defects/SS13_BUG002_Reproduction.png

### Regression Verification

Correction commit: PENDING

Regression test result: PENDING

---

## 6. BUG-003 - Illegal Cancellation of Shipped Orders

### Defect Information

| Field | Value |
|---|---|
| Defect ID | BUG-003 |
| Component | Order Lifecycle |
| Source file | bookstore/orders.py |
| Function | Bookstore.cancel() |
| Original line | 30 |
| Severity | Major |
| Priority | High |
| Requirements | LC-04, LC-07, LC-09, LC-10 |
| Test technique | State Transition Testing |
| Status | Confirmed - Pending correction |

### Description

The application permits cancellation of orders that
have already entered the SHIPPED terminal state.

According to the functional specification, only orders
in the PLACED state may be cancelled.

### Reproduction Steps

1. Initialize a bookstore with five units of SKU A.
2. Place an order for two units.
3. Ship the order.
4. Attempt to cancel the shipped order.
5. Verify the exception, order status, and inventory.

### Reproducing Test

tests/test_order_lifecycle.py::test_terminal_state_transition[ST-09]

### Expected and Actual Results

Expected:

- Cancellation raises ValueError.
- The order remains SHIPPED.
- Available inventory remains unchanged.

Observed:

- The expected ValueError was not raised.
- The state-transition test failed.

The observed pytest failure was:

    Failed: DID NOT RAISE ValueError

### Inventory Impact

The supplied implementation permits a shipped order
to enter the CANCELLED state and restores its quantity
to the available inventory.

For an order of two units from an initial stock of five,
the predicted incorrect behavior is restoration from
three units to five units.

The separate state-impact experiment records the
actual before-and-after values.

### Root Cause Analysis

The existing cancellation guard is:

    if order['status'] == 'CANCELLED':

It rejects repeated cancellation but does not reject
cancellation of SHIPPED orders.

The guard must reject every state other than PLACED.

### Business Impact

This defect violates the terminal-state constraint
and compromises inventory integrity.

Incorrect restoration of shipped inventory could
produce inaccurate stock availability and overselling.

### Proposed Correction

Replace the cancellation guard with:

    if order['status'] != 'PLACED':

### Evidence

- evidence/defect_detection/expanded_suite_original.txt
- evidence/defect_detection/BUG003_reproduction.txt
- evidence/defect_detection/BUG003_state_impact.txt
- evidence/screenshots/defects/SS14_BUG003_Reproduction.png
- evidence/screenshots/defects/SS14B_BUG003_Inventory_Impact.png

### Regression Verification

Correction commit: PENDING

Regression test result: PENDING

---

## 7. Defect Summary

| Defect | Severity | Technique | Failed cases | Status |
|---|---|---|---:|---|
| BUG-001 | Major | BVA | 1 | Confirmed |
| BUG-002 | Major | BVA | 2 | Confirmed |
| BUG-003 | Major | State Transition | 1 | Confirmed |

## 8. Test Infrastructure Troubleshooting

### Issue

The initial expanded test execution was interrupted
during test collection by a UnicodeDecodeError.

Pytest attempted to collect a text evidence file:

    evidence/defect_detection/test_collection.txt

The file was encoded as UTF-16, while the collection
process attempted to decode it as UTF-8.

### Resolution

A pytest.ini configuration file was introduced to
restrict normal test discovery to the tests directory.

Following the configuration change, all 128 intended
test cases were collected and executed successfully.

This issue was classified as a test infrastructure
problem rather than an application defect.

### Evidence

- evidence/troubleshooting/collection_encoding_error.txt
- evidence/troubleshooting/collection_error_results.xml

## 9. Preliminary Interpretation

The expanded suite detected defects that were not
identified by the original starter tests.

Despite achieving 100% statement coverage and
100% branch coverage, the original application still
contained three confirmed functional defects.

This demonstrates that structural coverage alone
does not establish functional correctness.

Specification-based assertions, boundary selection,
and state-transition validation are essential.

## 10. Correction Strategy

Each confirmed application defect will be corrected
in a separate Git commit.

The expanded test suite will remain unchanged during
the defect correction process.

Regression tests will be executed after each correction,
and actual results will be recorded before updating
the defect status to resolved.
