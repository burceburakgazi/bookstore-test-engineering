
# Continuous Integration and Pipeline Validation

## 1. Objective

The objective of the continuous integration experiment
was to verify that automated testing could detect
functional regressions following source code changes.

GitHub Actions was used to execute the regression
test suite in an independent Linux environment.

## 2. CI Configuration

The workflow configuration is located at:

    .github/workflows/tests.yml

The workflow is triggered by push and pull request
events.

The pipeline performs the following operations:

1. Checks out the repository.
2. Configures Python 3.12.
3. Installs project dependencies.
4. Executes the automated regression suite.
5. Measures statement and branch coverage.
6. Uploads the generated coverage XML artifact.

## 3. Execution Environment

| Component | Configuration |
|---|---|
| CI platform | GitHub Actions |
| Operating system | Ubuntu Linux |
| Python | 3.12 |
| Testing framework | pytest |
| Coverage tool | pytest-cov |
| Dependency specification | requirements.txt |
| Workflow file | .github/workflows/tests.yml |
| Main branch | main |
| Coverage artifact | coverage.xml |

## 4. Initial Successful Execution

The corrected application and improved regression
suite were pushed to the remote repository.

Commit:

    8b3be01

Commit message:

    docs: consolidate testing evidence and experimental results

GitHub Actions successfully executed the improved
test suite.

| Metric | Result |
|---|---:|
| Total tests | 131 |
| Passed tests | 131 |
| Failed tests | 0 |
| Statement coverage | 100% |
| Branch coverage | 100% |
| Pipeline status | SUCCESS |

The successful execution demonstrated that the
application and test suite were portable between
the local Windows environment and the Linux CI
environment.

Evidence:

- evidence/screenshots/ci/SS25_CI_Initial_Success.png
- evidence/screenshots/ci/SS26_CI_Test_Execution.png

## 5. Controlled Fault Injection

A temporary fault was deliberately introduced into
the premium discount threshold.

Correct implementation:

    if premium and subtotal >= 10000:
        return 15

Temporary faulty implementation:

    if premium and subtotal > 10000:
        return 15

The change reproduced the previously identified
BUG-001 boundary condition defect.

No test assertions were modified.

Fault injection commit:

    50ab9b0

Commit message:

    experiment: inject temporary discount threshold fault for CI validation

The expected failing test was:

    tests/test_discount.py::test_premium_discount_threshold[BVA-05]

Expected behavior:

- The regression suite detects the incorrect discount.
- Pytest returns a non-zero exit code.
- GitHub Actions reports a failed test execution.

The corresponding execution evidence is preserved in:

- evidence/screenshots/ci/SS27_CI_Controlled_Failure.png
- evidence/screenshots/ci/SS28_CI_Failure_Test_Logs.png

## 6. Fault Removal and Pipeline Recovery

The temporary fault was removed using git revert.

Command:

    git revert --no-edit HEAD

Restoration commit:

    c6dd510

Commit message:

    Revert "experiment: inject temporary discount threshold fault for CI validation"

The revert operation restored the correct inclusive
discount threshold without modifying the regression
test suite.

The restored application was pushed to the remote
repository to trigger another CI execution.

The restoration workflow evidence is preserved in:

- evidence/screenshots/ci/SS29_CI_Restored_Success.png

Following restoration, the local regression suite
was executed successfully with all 131 tests passing.

## 7. Experimental Sequence

| Stage | Commit | Purpose |
|---|---|---|
| Initial execution | 8b3be01 | Validate corrected implementation |
| Fault injection | 50ab9b0 | Evaluate regression detection |
| Fault removal | c6dd510 | Restore correct implementation |

The sequence was designed to demonstrate successful
execution, controlled failure and subsequent recovery.

The corresponding remote workflow outcomes are
documented in the CI screenshot evidence.

## 8. Coverage Artifact

The workflow generates a coverage XML report and
uploads it as a GitHub Actions artifact.

The artifact provides machine-readable information
about statement and branch coverage.

This supports independent inspection of the structural
coverage results produced by the CI environment.

## 9. Test Isolation

The deliberately order-dependent test experiments
were stored in the experiments directory.

The pytest.ini configuration restricts default
test discovery to the tests directory.

Consequently, experimental failing tests are isolated
from the normal CI regression suite.

## 10. Reproducibility

The CI test command can be reproduced locally:

    python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

Inspect the experimental commits:

    git show 8b3be01

    git show 50ab9b0

    git show c6dd510

Repository:

    https://github.com/burceburakgazi/bookstore-test-engineering

GitHub Actions:

    https://github.com/burceburakgazi/bookstore-test-engineering/actions

## 11. Limitations

The CI experiment evaluates the automated detection
of one deliberately introduced functional regression.

Successful CI execution does not establish the absence
of all possible application defects.

The pipeline evaluates the functional behavior covered
by the implemented regression suite.

## 12. Conclusion

The GitHub Actions workflow provides automated
regression testing and structural coverage measurement
following repository changes.

The controlled fault injection and restoration
experiment provides evidence for evaluating pipeline
failure detection and recovery.

The final corrected application passes all 131
regression tests.
