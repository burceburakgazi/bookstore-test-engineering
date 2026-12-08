
# Controlled Mutation Testing

## 1. Objective

The objective of mutation testing was to evaluate the
fault-detection effectiveness of the original starter
suite and the specification-based expanded test suite.

Structural coverage alone was not considered sufficient
evidence of test-suite effectiveness.

## 2. Experimental Baseline

All mutation experiments used the corrected application.

Corrected application commit: 8f12c33

Git tag: corrected-baseline

Both test suites passed against the unmodified corrected
implementation before mutation experiments were executed.

## 3. Experimental Methodology

A custom automated mutation runner was implemented
in experiments/mutation_runner.py.

The runner:

1. Creates an isolated temporary workspace.
2. Copies the corrected application and relevant tests.
3. Applies exactly one controlled mutation.
4. Executes the starter test suite.
5. Executes the expanded test suite.
6. Records outcomes and killing test identifiers.
7. Removes the temporary workspace.
8. Repeats the procedure for the next mutant.

The original project source files remain unchanged.

The same 17 mutations were evaluated in both rounds.

## 4. Mutation Catalogue

| ID | Component | Mutation |
|---|---|---|
| M01 | Discount | Inclusive threshold changed to exclusive |
| M02 | Shipping | Inclusive threshold changed to exclusive |
| M03 | Validation | Negative subtotal check includes zero |
| M04 | Discount | Premium discount 15 changed to 10 |
| M05 | Discount | Premium discount 10 changed to 5 |
| M06 | Discount | Coupon discount 5 changed to 0 |
| M07 | Shipping | Premium shipping 500 changed to 1000 |
| M08 | Shipping | Express shipping 1500 changed to 1000 |
| M09 | Discount | Logical AND changed to OR |
| M10 | Order total | Discount subtraction changed to addition |
| M11 | Inventory | Exact-stock orders incorrectly rejected |
| M12 | Validation | Zero quantity incorrectly accepted |
| M13 | Validation | Zero unit price incorrectly accepted |
| M14 | Inventory | Stock reduction changed to addition |
| M15 | Cancellation | Stock restoration changed to subtraction |
| M16 | Lifecycle | Cancellation guard weakened |
| M17 | Integration | Coupon incorrectly disables express shipping |

Exact source locations, replacement expressions,
execution outcomes and killing test identifiers are
provided in the generated mutation_results.csv files.

## 5. Classification Rules

KILLED:
At least one test failed because of the mutation.

SURVIVED:
All selected tests passed against the mutant.

INVALID:
The mutation or its execution could not be evaluated.

TIMEOUT:
Execution exceeded the defined time limit.

EQUIVALENT:
The mutant is behaviorally equivalent to the original
implementation for all valid inputs.

All 17 selected mutants were eventually killed by
the improved suite. Therefore, none of these mutants
was classified as equivalent.

No invalid or timed-out mutants were observed.

## 6. Mutation Score

Mutation score is calculated as:

    MS = K / (K + S) * 100

Where:

- K is the number of killed mutants.
- S is the number of non-equivalent surviving mutants.

Equivalent, invalid and timed-out mutants are excluded
from the applicable denominator.

## 7. Round 1 Results

| Metric | Starter suite | Expanded suite |
|---|---:|---:|
| Test cases | 2 | 128 |
| Mutants | 17 | 17 |
| Killed | 1 | 16 |
| Survived | 16 | 1 |
| Invalid | 0 | 0 |
| Timeout | 0 | 0 |
| Mutation score | 5.88% | 94.12% |

The starter suite killed M14 only.

The expanded suite killed M01 through M16.

M17 survived both test suites.

The expanded suite improved mutation effectiveness
by 88.24 percentage points compared with the starter suite.

## 8. Surviving Mutant Analysis

### M17 - Coupon and Express Shipping Interaction

The original implementation independently passes
the express shipping option to shipping_fee().

The mutant replaces the express argument with:

    express and not coupon

Consequently, using a coupon incorrectly disables
express shipping.

A distinguishing valid input is:

- Subtotal: 5000 cents
- Premium: False
- Coupon: True
- Express: True

Correct total:

    5000 - 250 + 1500 = 6250 cents

Mutated total:

    5000 - 250 + 1000 = 5750 cents

The different results demonstrate that M17 is
non-equivalent.

The original expanded suite tested discount and shipping
rules individually but omitted their combined behavior
for a non-premium customer below the free-shipping threshold.

This was classified as an integration testing gap.

## 9. Mutation-Driven Test Improvement

Three parameterized test cases were introduced in:

tests/test_order_total.py

Test function:

test_coupon_preserves_express_shipping

| Test ID | Subtotal | Expected total |
|---|---:|---:|
| M17-01 | 5000 | 6250 |
| M17-02 | 14999 | 15750 |
| M17-03 | 15000 | 14250 |

All three cases use a non-premium customer with
coupon and express shipping enabled.

The first two cases distinguish M17 from the
correct implementation.

The third case verifies the free-shipping boundary.

Test improvement commit: 907a6c9

The expanded suite increased from 128 to 131 tests.

## 10. Round 2 Results

| Metric | Starter suite | Improved suite |
|---|---:|---:|
| Test cases | 2 | 131 |
| Mutants | 17 | 17 |
| Killed | 1 | 17 |
| Survived | 16 | 0 |
| Invalid | 0 | 0 |
| Timeout | 0 | 0 |
| Mutation score | 5.88% | 100.00% |

The same mutation catalogue was reused.

The improved suite eliminated the remaining surviving
mutant without modifying the corrected application.

The mutation score increased from 94.12% to 100.00%,
representing an improvement of 5.88 percentage points.

## 11. Overall Comparison

| Suite | Test cases | Killed | Survived | Score |
|---|---:|---:|---:|---:|
| Starter | 2 | 1 | 16 | 5.88% |
| Expanded | 128 | 16 | 1 | 94.12% |
| Improved | 131 | 17 | 0 | 100.00% |

## 12. Interpretation

The expanded test suite achieved complete statement
and branch coverage before all selected mutants
could be detected.

The surviving M17 mutant demonstrated that structural
coverage does not necessarily expose missing
interactions between input conditions.

Mutation-driven testing improved the functional
effectiveness of the suite while structural coverage
remained at 100%.

## 13. Limitations

The mutation catalogue contains 17 manually designed,
controlled mutations.

The results apply to this selected mutation catalogue
and do not demonstrate the absence of every possible
software defect.

A mutation score of 100% does not establish absolute
software correctness.

## 14. Reproducibility

Execute the experiment using:

    python experiments/mutation_runner.py --round round1

    python experiments/mutation_runner.py --round round2

The runner refuses to overwrite an existing round
directory. Existing results must be archived before
repeating an experiment.

Round 1 used the 128-test suite preserved at the
mutation-round1 tag.

Round 2 used the 131-test suite preserved at the
mutation-round2 tag.

## 15. Evidence

Round 1:
- evidence/mutation/round1/mutation_results.csv
- evidence/mutation/round1/mutation_summary.csv
- evidence/mutation/round1/mutation_summary.txt
- evidence/mutation/round1/logs/

Round 2:
- evidence/mutation/round2/mutation_results.csv
- evidence/mutation/round2/mutation_summary.csv
- evidence/mutation/round2/mutation_summary.txt
- evidence/mutation/round2/logs/

Git references:

- 49ac2b2: mutation-round1
- 907a6c9: mutation-driven test improvement
- 4598a60: mutation-round2
