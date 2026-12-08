
# Defect Discovery, Reproduction and Correction

## 1. Overview

This document presents the application defects identified through
systematic specification-based testing of the Online Bookstore
application.

The original implementation was preserved in Git to ensure
experimental reproducibility and traceability.

- Original baseline commit: 9fbfe2b
- Original baseline tag: baseline-original
- Expanded test suite commit: 4a91d31
- Pre-correction evidence commit: 20398c8
- Pre-correction evidence tag: defects-confirmed
- Corrected baseline commit: 8f12c33
- Corrected baseline tag: corrected-baseline

The original starter test suite contained two test cases.
Both starter tests passed despite the presence of three
functional defects.

The specification-based expanded suite revealed four failing
test cases associated with three distinct application defects.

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

Two failing inventory tests were associated with the same
incorrect boundary condition and were therefore classified
as one application defect.

All confirmed defects were reproduced and documented before
application corrections were performed.

## 3. Severity and Priority Classification

Severity represents the impact of a defect on application
correctness, reliability and business operations.

Priority represents the urgency of its correction.

The classifications used in this document are engineering
assessments based on the functional requirements and
potential business impact.

| Severity | Description |
|---|---|
| Critical | Prevents essential system operation or causes severe corruption |
| Major | Violates an important functional requirement |
| Minor | Produces a limited functional impact |
| Low | Produces a negligible or cosmetic impact |

All three confirmed application defects were classified
as Major severity and High priority because they violate
essential pricing, inventory or order lifecycle requirements.

---

## 4. BUG-001 - Incorrect Premium Discount Threshold

### 4.1. Defect Information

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
| Status | RESOLVED |
| Correction commit | 5e2c35e |

### 4.2. Description

Premium customers with a subtotal of exactly 10000 cents
incorrectly received a 10% discount instead of the required
15% discount.

The functional specification defines an inclusive threshold
for the higher premium discount category.

### 4.3. Reproduction Steps

1. Set the subtotal to 10000 cents.
2. Set premium to True.
3. Set coupon to False.
4. Invoke discount_rate().
5. Compare the returned discount rate with the expected rate.

### 4.4. Reproducing Test

    tests/test_discount.py::test_premium_discount_threshold[BVA-05]

Reproduction command:

    python -m pytest "tests/test_discount.py::test_premium_discount_threshold[BVA-05]" -v --tb=short

### 4.5. Expected and Actual Results

| Property | Expected | Actual before correction |
|---|---|---|
| Discount rate | 15% | 10% |
| Discount amount | 1500 cents | 1000 cents |
| Test result | PASS | FAIL |

The observed assertion failure was:

    assert 10 == 15

### 4.6. Root Cause Analysis

The original implementation used an exclusive comparison:

    if premium and subtotal > 10000:
        return 15

The greater-than operator excluded the exact threshold
of 10000 cents.

Consequently, the boundary value was incorrectly assigned
to the lower premium discount category.

This defect is classified as a relational operator and
boundary condition error.

### 4.7. Business Impact

Eligible premium customers received a smaller discount
than specified.

At the affected boundary, the discount difference was
500 cents.

The defect could result in incorrect customer charges,
inconsistent pricing and reduced customer satisfaction.

### 4.8. Implemented Correction

Original implementation:

    if premium and subtotal > 10000:
        return 15

Corrected implementation:

    if premium and subtotal >= 10000:
        return 15

The exclusive comparison was replaced with an inclusive
comparison.

The correction preserves the specified discount threshold.

### 4.9. Regression Verification

Correction commit:

    5e2c35e

Commit message:

    fix: include exact premium discount threshold (BUG-001)

Regression execution results:

| Metric | Result |
|---|---:|
| Executed tests | 128 |
| Passed | 125 |
| Failed | 3 |
| Execution time | 0.20 seconds |

The original BVA-05 test failure was eliminated.

The remaining three failures were associated with BUG-002
and BUG-003.

No test assertion was weakened or modified during
the correction.

The final regression suite confirmed that the corrected
discount threshold satisfies the functional specification.

Final status: RESOLVED.

### 4.10. Evidence

- evidence/defect_detection/expanded_suite_original.txt
- evidence/defect_detection/BUG001_reproduction.txt
- evidence/defect_detection/BUG001_after_fix.txt
- evidence/screenshots/defects/SS12_BUG001_Reproduction.png

---

## 5. BUG-002 - Exact-Stock Order Rejection

### 5.1. Defect Information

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
| Status | RESOLVED |
| Correction commit | 010e070 |

### 5.2. Description

The application incorrectly rejected valid orders when
the requested quantity was exactly equal to the available
inventory.

The functional specification permits customers to
purchase the entire available stock.

### 5.3. Reproduction Steps

Scenario A:

1. Initialize a bookstore with five units of SKU A.
2. Use a unique order identifier.
3. Place an order for five units.
4. Use a positive unit price of 2000 cents.
5. Observe the returned result and inventory state.

Scenario B:

1. Initialize a bookstore with one unit of SKU A.
2. Place an order for one unit.
3. Use a positive unit price of 2000 cents.
4. Observe the returned result and inventory state.

### 5.4. Reproducing Tests

    tests/test_inventory.py::test_valid_order_quantities[BVA-20]

    tests/test_inventory.py::test_order_from_single_unit_stock

Reproduction command:

    python -m pytest "tests/test_inventory.py::test_valid_order_quantities[BVA-20]" "tests/test_inventory.py::test_order_from_single_unit_stock" -v --tb=short

### 5.5. Expected and Actual Results

| Scenario | Stock | Quantity | Expected | Actual before correction |
|---|---:|---:|---|---|
| BVA-20 | 5 | 5 | Accepted | ValueError |
| BVA-23 | 1 | 1 | Accepted | ValueError |

The observed exception was:

    ValueError: insufficient stock

For both scenarios, the expected remaining inventory
after successful order placement was zero.

Both valid orders were incorrectly rejected by the
original implementation.

### 5.6. Root Cause Analysis

The original implementation used:

    if quantity >= self.stock[sku]:
        raise ValueError('insufficient stock')

This condition rejected both quantities greater than
available stock and quantities equal to available stock.

According to the specification, only quantities greater
than the available stock should be rejected by this
inventory condition.

The two failing test cases therefore originated from
the same underlying relational operator defect.

### 5.7. Business Impact

Customers could not purchase the last available units
of a product.

A product with exactly one unit remaining could not
be purchased through any valid positive-quantity order.

The defect prevented legitimate transactions and
could result in lost sales and inaccurate product
availability behavior.

### 5.8. Implemented Correction

Original implementation:

    if quantity >= self.stock[sku]:
        raise ValueError('insufficient stock')

Corrected implementation:

    if quantity > self.stock[sku]:
        raise ValueError('insufficient stock')

The corrected condition permits orders equal to
available inventory while continuing to reject
orders exceeding the available quantity.

### 5.9. Regression Verification

Correction commit:

    010e070

Commit message:

    fix: allow orders equal to available inventory (BUG-002)

Regression execution results:

| Metric | Result |
|---|---:|
| Executed tests | 128 |
| Passed | 127 |
| Failed | 1 |
| Execution time | 0.19 seconds |

Both exact-stock boundary test failures were eliminated.

The only remaining failure was associated with BUG-003.

The corrected application accepts valid exact-stock
orders and reduces the available inventory to zero.

Existing negative tests continue to reject quantities
exceeding available stock.

No test assertion was weakened or modified during
the correction.

Final status: RESOLVED.

### 5.10. Evidence

- evidence/defect_detection/expanded_suite_original.txt
- evidence/defect_detection/BUG002_reproduction.txt
- evidence/defect_detection/BUG002_after_fix.txt
- evidence/screenshots/defects/SS13_BUG002_Reproduction.png

---

## 6. BUG-003 - Illegal Cancellation of Shipped Orders

### 6.1. Defect Information

| Field | Value |
|---|---|
| Defect ID | BUG-003 |
| Component | Order Lifecycle |
| Source file | bookstore/orders.py |
| Function | Bookstore.cancel() |
| Original line | 30 |
| Severity | Major |
| Priority | High |
| Requirements | Cancellation eligibility, terminal-state integrity, inventory preservation |
| Test technique | State Transition Testing |
| Status | RESOLVED |
| Correction commit | 8f12c33 |

### 6.2. Description

The application incorrectly permitted cancellation of
orders that had already entered the SHIPPED terminal
state.

According to the functional specification, only orders
in the PLACED state may be cancelled.

The illegal state transition also caused previously
shipped inventory to be incorrectly restored.

### 6.3. Reproduction Steps

1. Initialize a bookstore with five units of SKU A.
2. Place order O1 for two units.
3. Use a unit price of 2000 cents.
4. Ship order O1.
5. Record the current inventory and order state.
6. Attempt to cancel the shipped order.
7. Observe the exception behavior, resulting inventory
   and order status.

### 6.4. Reproducing Test

    tests/test_order_lifecycle.py::test_terminal_state_transition[ST-09]

Reproduction command:

    python -m pytest "tests/test_order_lifecycle.py::test_terminal_state_transition[ST-09]" -v --tb=short

### 6.5. Expected and Actual Results

Expected behavior:

- Cancellation raises ValueError.
- The order remains in the SHIPPED state.
- Available inventory remains unchanged.
- Existing order information is preserved.

Observed behavior:

- The expected ValueError was not raised.
- The order was incorrectly cancelled.
- Previously shipped inventory was restored.

The observed pytest failure was:

    Failed: DID NOT RAISE ValueError

### 6.6. Inventory Impact Experiment

A separate controlled experiment was conducted to
observe the state and inventory changes directly.

The observed results were:

| Property | Before cancellation | After cancellation |
|---|---|---|
| Available inventory | 3 | 5 |
| Order status | SHIPPED | CANCELLED |
| Order quantity | 2 | 2 |
| Order total | 5000 cents | 5000 cents |

Observed terminal output:

    Before cancellation:
    {'A': 3}
    {'O1': {'sku': 'A', 'quantity': 2,
    'total': 5000, 'status': 'SHIPPED'}}

    After cancellation:
    {'A': 5}
    {'O1': {'sku': 'A', 'quantity': 2,
    'total': 5000, 'status': 'CANCELLED'}}

The experiment confirmed an incorrect restoration of
two inventory units.

This demonstrates that the defect affected both
order lifecycle correctness and inventory integrity.

### 6.7. Root Cause Analysis

The original cancellation guard was:

    if order['status'] == 'CANCELLED':
        raise ValueError('invalid transition')

The condition rejected repeated cancellation but did
not reject cancellation of SHIPPED orders.

As a result, the implementation permitted an illegal
transition from SHIPPED to CANCELLED.

The guard must reject every state other than PLACED.

### 6.8. Business Impact

The defect violated the terminal-state constraint
and compromised inventory integrity.

Previously shipped products could incorrectly become
available for subsequent purchases.

In a real e-commerce environment, this behavior could
lead to:

- Incorrect stock availability.
- Overselling.
- Inconsistent order records.
- Invalid cancellation operations.
- Operational and customer-service problems.

### 6.9. Implemented Correction

Original implementation:

    if order['status'] == 'CANCELLED':
        raise ValueError('invalid transition')

Corrected implementation:

    if order['status'] != 'PLACED':
        raise ValueError('invalid transition')

The corrected guard permits cancellation exclusively
for orders in the PLACED state.

Both SHIPPED and CANCELLED orders are rejected before
any inventory restoration or state modification occurs.

### 6.10. Corrected State Transition Behavior

| Current state | Operation | Expected outcome |
|---|---|---|
| PLACED | cancel | Allowed |
| SHIPPED | cancel | ValueError |
| CANCELLED | cancel | ValueError |

For invalid transitions, existing inventory and
order records must remain unchanged.

### 6.11. Regression Verification

Correction commit:

    8f12c33

Commit message:

    fix: restrict cancellation to placed orders (BUG-003)

Regression execution results:

| Metric | Result |
|---|---:|
| Executed tests | 128 |
| Passed | 128 |
| Failed | 0 |
| Execution time | 0.14 seconds |

The ST-09 failure was eliminated.

All other lifecycle tests continued to pass.

The corrected implementation rejects invalid
terminal-state transitions while preserving valid
cancellation behavior.

No test assertion was weakened or modified during
the correction.

Final status: RESOLVED.

### 6.12. Evidence

- evidence/defect_detection/expanded_suite_original.txt
- evidence/defect_detection/BUG003_reproduction.txt
- evidence/defect_detection/BUG003_state_impact.txt
- evidence/defect_detection/BUG003_after_fix.txt
- evidence/screenshots/defects/SS14_BUG003_Reproduction.png
- evidence/screenshots/defects/SS14B_BUG003_Inventory_Impact.png

---

## 7. Consolidated Defect Summary

| Defect ID | Component | Severity | Priority | Failed cases | Correction commit | Status |
|---|---|---|---|---:|---|---|
| BUG-001 | Pricing | Major | High | 1 | 5e2c35e | RESOLVED |
| BUG-002 | Inventory | Major | High | 2 | 010e070 | RESOLVED |
| BUG-003 | Order Lifecycle | Major | High | 1 | 8f12c33 | RESOLVED |

Total confirmed defects: 3

Total initially failing test cases: 4

Total resolved defects: 3

Remaining known application defects: 0

All confirmed defects were corrected independently.

## 8. Regression Testing Progression

The expanded test suite was executed after each
application correction.

| Execution stage | Total tests | Passed | Failed | Pass rate |
|---|---:|---:|---:|---:|
| Original implementation | 128 | 124 | 4 | 96.875% |
| After BUG-001 correction | 128 | 125 | 3 | 97.656% |
| After BUG-002 correction | 128 | 127 | 1 | 99.219% |
| After BUG-003 correction | 128 | 128 | 0 | 100% |
| Final improved test suite | 131 | 131 | 0 | 100% |

The original expanded test suite remained unchanged
throughout the application correction process.

Three additional test cases were introduced later
during mutation-driven test improvement.

These additional tests were not used to replace or
weaken any original assertion.

## 9. Independent Correction Commits

Each confirmed application defect is represented by
a separate correction commit.

| Commit | Description |
|---|---|
| 5e2c35e | fix: include exact premium discount threshold (BUG-001) |
| 010e070 | fix: allow orders equal to available inventory (BUG-002) |
| 8f12c33 | fix: restrict cancellation to placed orders (BUG-003) |

The inventory and cancellation corrections were initially
included in one local commit. Before publication to GitHub,
that commit was separated into two independent commits
without altering the final application or test suite.

The original experimental regression records were preserved.

The corrected application was preserved using the
corrected-baseline Git tag.

The original starter application remains accessible
using the baseline-original tag.

The final application was compared against the original
baseline to confirm that the intended functional
corrections were applied.

Evidence:

- evidence/screenshots/defects/SS15_Individual_Defect_Correction_Commits.png
- evidence/screenshots/defects/SS15B_Application_Corrections_Diff.png
- evidence/screenshots/defects/SS16_Corrected_Implementation_Test_Results.png

## 10. Test Infrastructure Troubleshooting

### 10.1. Observed Issue

The initial expanded test execution was interrupted
during test collection by a UnicodeDecodeError.

Pytest attempted to collect the following text evidence
file:

    evidence/defect_detection/test_collection.txt

The file had been generated using Windows PowerShell
and was encoded as UTF-16.

The collection process attempted to decode the file
as UTF-8.

The observed error was:

    UnicodeDecodeError: 'utf-8' codec can't decode byte
    0xff in position 0: invalid start byte

### 10.2. Root Cause

The default test discovery process included directories
containing experimental evidence.

A text evidence file beginning with test_ was therefore
included in collection.

The file encoding was incompatible with the attempted
UTF-8 decoding operation.

### 10.3. Resolution

A pytest.ini configuration file was introduced to
restrict normal test discovery to the tests directory.

Configuration:

    [pytest]
    testpaths = tests
    python_files = test_*.py
    python_classes = Test*
    python_functions = test_*

Configuration commit:

    af9cbc3

Commit message:

    fix: isolate pytest discovery from evidence and experimental directories

Following this configuration change, all 128 intended
test cases were collected and executed.

The same configuration also isolates controlled
mutation and order-dependent test experiments from
the normal regression suite.

### 10.4. Classification

This issue was classified as a test infrastructure
problem rather than an application defect.

It is excluded from the application defect count.

### 10.5. Evidence

- evidence/troubleshooting/collection_encoding_error.txt
- evidence/troubleshooting/collection_error_results.xml

## 11. Coverage and Defect Detection Analysis

| Metric | Starter suite | Expanded original | Corrected suite | Final suite |
|---|---:|---:|---:|---:|
| Test cases | 2 | 128 | 128 | 131 |
| Passed | 2 | 124 | 128 | 131 |
| Failed | 0 | 4 | 0 | 0 |
| Statement coverage | 60.00% | 100% | 100% | 100% |
| Branch coverage | 42.31% | 100% | 100% | 100% |

The original application achieved 100% statement
coverage and 100% branch coverage under the expanded
test suite while still containing three confirmed
functional defects.

This demonstrates that structural coverage does not
guarantee functional correctness.

Specification-based assertions, carefully selected
boundary values and state transition validation
were essential to identifying the defects.

## 12. Final Regression Verification

Following defect correction and mutation-driven
test improvement, the final regression suite was
executed with structural coverage measurement.

| Metric | Final result |
|---|---:|
| Total test cases | 131 |
| Passed test cases | 131 |
| Failed test cases | 0 |
| Test pass rate | 100% |
| Covered statements | 50/50 |
| Covered branches | 26/26 |
| Statement coverage | 100% |
| Branch coverage | 100% |
| Execution time with coverage | 0.59 seconds |

Final verification evidence:

- evidence/coverage/final_coverage.xml
- evidence/coverage/final_test_results.xml
- evidence/coverage/final_test_output.txt

The final application source was compared against
the corrected-baseline tag.

No application source differences were observed.

## 13. Reproducibility

Execute the final regression suite:

    python -m pytest tests/ -v

Execute the regression suite with coverage:

    python -m pytest tests/ --cov=bookstore --cov-branch --cov-report=term-missing

Inspect individual correction commits:

    git show 5e2c35e

    git show 010e070

    git show 8f12c33

Inspect the application corrections:

    git diff baseline-original corrected-baseline -- bookstore/

Compare the corrected baseline with the final
application source:

    git diff corrected-baseline -- bookstore/

The original and corrected application versions
remain accessible through their Git tags.

The recorded reproduction commands are intended
to reproduce the original failures when executed
against the preserved defective implementation.

The same tests are expected to pass against the
corrected implementation.

## 14. Limitations

The investigation was limited to the functional
requirements and valid input domains defined in
the project specification.

The absence of failing tests in the final suite
does not establish the absence of all possible
software defects.

Severity and priority classifications represent
engineering judgments rather than measured
production business losses.

Structural coverage measures exercised program
elements but does not guarantee exhaustive
functional or path coverage.

## 15. Conclusion

Systematic specification-based testing revealed
three functional defects that were not detected
by the original starter test suite.

Boundary Value Analysis identified incorrect
pricing and inventory boundary conditions.

State Transition Testing identified an illegal
order cancellation operation that also affected
inventory integrity.

All three confirmed defects were corrected in
separate Git commits.

Regression testing verified that the corrections
eliminated the observed failures without weakening
the original test assertions.

The final improved test suite contains 131 passing
test cases and achieves 100% statement coverage
and 100% branch coverage.

The investigation demonstrates the importance of
combining systematic test design, meaningful
assertions, defect reproduction, version control
and regression verification to improve software
quality and reliability.
