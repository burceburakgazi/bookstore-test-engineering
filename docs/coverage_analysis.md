
# Structural Coverage Analysis

## 1. Objective

Statement and branch coverage were measured to evaluate
the structural completeness of the automated test suites.

Coverage was measured using pytest-cov and coverage.py.

## 2. Coverage Formulas

Statement coverage:

    Covered statements / Total statements * 100

Branch coverage:

    Covered branches / Total branches * 100

Combined coverage is reported separately by the coverage
tool and must not be confused with statement coverage.

## 3. Starter Test Suite

The original two starter tests covered:

- 30 of 50 statements.
- 11 of 26 branches.

Statement coverage:

    30 / 50 * 100 = 60.00%

Branch coverage:

    11 / 26 * 100 = 42.31%

Combined coverage:

    (30 + 11) / (50 + 26) * 100 = 53.95%

The coverage tool rounded the combined result to 54%.

## 4. Expanded Test Suite

The expanded suite contained 128 tests.

The original application was evaluated before
defect correction.

Results:

- Statements covered: 50/50.
- Branches covered: 26/26.
- Statement coverage: 100%.
- Branch coverage: 100%.
- Passed tests: 124.
- Failed tests: 4.

Three application defects were confirmed.

## 5. Corrected Implementation

After correcting the three confirmed defects:

- All 128 tests passed.
- Statement coverage remained 100%.
- Branch coverage remained 100%.

## 6. Final Improved Suite

Following mutation-driven test improvement:

- Total tests: 131.
- Passed tests: 131.
- Failed tests: 0.
- Statement coverage: 100%.
- Branch coverage: 100%.
- Execution time: 0.59 seconds.

## 7. Final Module-Level Coverage

| Module | Statements | Missed | Branches | Partial | Coverage |
|---|---:|---:|---:|---:|---:|
| __init__.py | 0 | 0 | 0 | 0 | 100% |
| orders.py | 27 | 0 | 10 | 0 | 100% |
| pricing.py | 23 | 0 | 16 | 0 | 100% |
| Total | 50 | 0 | 26 | 0 | 100% |

## 8. Comparative Results

| Metric | Starter | Expanded original | Corrected | Final |
|---|---:|---:|---:|---:|
| Test cases | 2 | 128 | 128 | 131 |
| Passed | 2 | 124 | 128 | 131 |
| Failed | 0 | 4 | 0 | 0 |
| Statement coverage | 60% | 100% | 100% | 100% |
| Branch coverage | 42.31% | 100% | 100% | 100% |

Statement coverage improved by 40 percentage points.

Branch coverage improved by 57.69 percentage points.

## 9. Missed Coverage Analysis

The starter suite left 20 statements and 15 branches
uncovered.

The expanded suite addressed structural gaps through:

- Equivalence partitioning.
- Boundary value analysis.
- Decision table testing.
- State transition testing.
- Negative testing.
- Functional integration testing.

No uncovered statements or branches remained in the
expanded and final suites.

## 10. Relationship Between Coverage and Correctness

The original application achieved 100% statement and
branch coverage under the expanded test suite while
three confirmed defects remained.

Additionally, M17 survived mutation testing despite
complete structural coverage.

Three targeted integration cases were added, increasing
the mutation score from 94.12% to 100%.

These observations demonstrate that coverage measures
code execution rather than complete functional correctness.

## 11. Limitations

Statement and branch coverage do not guarantee exhaustive
path coverage or complete input-combination coverage.

The reported 100% coverage and mutation score must be
interpreted within the tested application scope and
selected mutation catalogue.

## 12. Evidence

- evidence/baseline/coverage_summary.txt
- evidence/coverage/expanded_original_summary.txt
- evidence/coverage/expanded_original_coverage.xml
- evidence/coverage/corrected_coverage_summary.txt
- evidence/coverage/corrected_coverage.xml
- evidence/coverage/final_coverage.xml
- evidence/coverage/final_test_results.xml
- evidence/coverage/final_test_output.txt
