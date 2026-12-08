
# Flaky Tests and Test Isolation

## 1. Objective

The objective was to investigate test-order dependency,
identify its root cause and demonstrate the effectiveness
of test isolation through repeated executions.

## 2. Experimental Design

A controlled order-dependent test scenario was introduced
outside the normal regression test directory.

Two versions were implemented:

Before isolation:
experiments/flaky/test_shared_state_before.py

After isolation:
experiments/flaky/test_shared_state_after.py

The corrected application source code remained unchanged.

## 3. Root Cause

The original experimental tests shared a mutable
Bookstore instance at module level.

Test A placed an order for two units from an initial
inventory of five units.

Test B expected the initial inventory to contain five
units and the order collection to be empty.

When Test A executed before Test B, the shared inventory
was modified before the initial-state assertions.

Therefore, Test B depended on test execution order.

## 4. Test Order Analysis

| Order | First test | Second test | Expected run result |
|---|---|---|---|
| A -> B | Place order | Verify initial state | FAIL |
| B -> A | Verify initial state | Place order | PASS |

The behavior was deterministic for each specified order,
but the overall test-suite result changed when the
execution order changed.

## 5. Isolation Fix

A function-scoped pytest fixture was introduced.

Each test received an independent Bookstore instance
with an initial inventory of five units.

The test assertions were preserved.

The correction eliminated shared mutable state rather
than weakening the expected outcomes.

## 6. Repeated Execution Methodology

An automated experiment runner was implemented in:

experiments/flaky_runner.py

The runner executed:

- 20 runs before the isolation fix.
- 20 runs after the isolation fix.
- 10 executions of each test order per phase.
- 40 independent pytest processes in total.

The test order was alternated deterministically.

Each execution result and its raw output were recorded.

## 7. Experimental Results

| Metric | Before fix | After fix |
|---|---:|---:|
| Total runs | 20 | 20 |
| Passed runs | 10 | 20 |
| Failed runs | 10 | 0 |
| Invalid runs | 0 | 0 |
| Pass rate | 50.00% | 100.00% |
| Failure rate | 50.00% | 0.00% |

The run-level failure rate decreased by
50 percentage points.

All post-fix executions passed.

## 8. Interpretation

The experiment demonstrated that shared mutable
state can introduce order-dependent test failures.

The function-scoped fixture provided independent
initial conditions for every test.

After the isolation fix, both execution orders
produced consistent successful outcomes.

The experiment supports the importance of independent
test fixtures and reproducible test environments.

## 9. Limitations

The before-fix failure rate of 50% reflects the balanced
experimental selection of two test orders.

It should not be interpreted as an estimate of the
probability of spontaneous failures in a production
environment.

This experiment investigates test-order dependency,
not every possible source of test flakiness.

## 10. Regression Suite Isolation

The deliberately defective experimental tests were
stored outside the normal tests directory.

The pytest.ini configuration restricted default
test discovery to the tests directory.

After the experiment, the normal regression suite
was executed successfully:

    131 passed in 0.23 seconds

No application source differences were observed
against the corrected-baseline tag.

## 11. Reproducibility

Execute:

    python experiments/flaky_runner.py

To verify the regular regression suite:

    python -m pytest -q

## 12. Evidence

- evidence/flaky/flaky_results.csv
- evidence/flaky/flaky_summary.csv
- evidence/flaky/flaky_summary.txt
- evidence/flaky/logs/before/
- evidence/flaky/logs/after/
- evidence/screenshots/flaky/
