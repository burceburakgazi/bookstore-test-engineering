
import csv
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "evidence" / "flaky"

RUNS = 20

TEST_A = "test_place_order"
TEST_B = "test_initial_inventory"

PHASES = {
    "before": "experiments/flaky/test_shared_state_before.py",
    "after": "experiments/flaky/test_shared_state_after.py",
}


def run_experiment(phase, test_file):
    """Execute both test orders repeatedly."""

    rows = []

    logs_dir = OUTPUT_DIR / "logs" / phase
    logs_dir.mkdir(parents=True, exist_ok=True)

    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT)
    environment["PYTHONIOENCODING"] = "utf-8"
    environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    environment.pop("PYTEST_ADDOPTS", None)

    print(f"\nPHASE: {phase.upper()}")
    print("-" * 60)

    for run_number in range(1, RUNS + 1):

        if run_number % 2 == 1:
            first, second = TEST_A, TEST_B
            order = "A -> B"
        else:
            first, second = TEST_B, TEST_A
            order = "B -> A"

        command = [
            sys.executable,
            "-m",
            "pytest",
            "-v",
            "--tb=short",
            "-p",
            "no:cacheprovider",
            f"{test_file}::{first}",
            f"{test_file}::{second}",
        ]

        result = subprocess.run(
            command,
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )

        log_file = logs_dir / f"run_{run_number:02d}.txt"

        log_file.write_text(
            result.stdout + "\n" + result.stderr,
            encoding="utf-8",
        )

        if result.returncode == 0:
            outcome = "PASSED"
        elif result.returncode == 1:
            outcome = "FAILED"
        else:
            outcome = "INVALID"

        row = {
            "phase": phase,
            "run": run_number,
            "test_order": order,
            "first_test": first,
            "second_test": second,
            "outcome": outcome,
            "return_code": result.returncode,
            "log_file": str(log_file.relative_to(ROOT)),
        }

        rows.append(row)

        print(
            f"Run {run_number:02d} | "
            f"Order: {order} | "
            f"{outcome}"
        )

    return rows


def write_csv(path, rows):
    """Export experiment results."""

    with path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys()),
        )

        writer.writeheader()
        writer.writerows(rows)


def summarize(rows):
    """Calculate run-level failure and success rates."""

    summary_rows = []

    for phase in PHASES:

        phase_rows = [
            row for row in rows
            if row["phase"] == phase
        ]

        passed = sum(
            row["outcome"] == "PASSED"
            for row in phase_rows
        )

        failed = sum(
            row["outcome"] == "FAILED"
            for row in phase_rows
        )

        invalid = sum(
            row["outcome"] == "INVALID"
            for row in phase_rows
        )

        valid = passed + failed

        pass_rate = (
            100 * passed / valid
            if valid else 0
        )

        failure_rate = (
            100 * failed / valid
            if valid else 0
        )

        summary_rows.append({
            "phase": phase,
            "total_runs": len(phase_rows),
            "passed_runs": passed,
            "failed_runs": failed,
            "invalid_runs": invalid,
            "pass_rate_percent": f"{pass_rate:.2f}",
            "failure_rate_percent": f"{failure_rate:.2f}",
        })

    return summary_rows


def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("BOOKSTORE FLAKY TEST INVESTIGATION")
    print("=" * 60)

    print(f"Runs per phase: {RUNS}")
    print("Method: Controlled alternating test order")
    print("A: test_place_order")
    print("B: test_initial_inventory")

    all_rows = []

    for phase, test_file in PHASES.items():
        all_rows.extend(
            run_experiment(phase, test_file)
        )

    write_csv(
        OUTPUT_DIR / "flaky_results.csv",
        all_rows,
    )

    summary_rows = summarize(all_rows)

    write_csv(
        OUTPUT_DIR / "flaky_summary.csv",
        summary_rows,
    )

    lines = [
        "FLAKY TEST INVESTIGATION SUMMARY",
        "=" * 60,
        "",
    ]

    for row in summary_rows:
        lines.extend([
            f"PHASE: {row['phase'].upper()}",
            f"Total runs: {row['total_runs']}",
            f"Passed runs: {row['passed_runs']}",
            f"Failed runs: {row['failed_runs']}",
            f"Invalid runs: {row['invalid_runs']}",
            f"Pass rate: {row['pass_rate_percent']}%",
            f"Failure rate: {row['failure_rate_percent']}%",
            "",
        ])

    summary = "\n".join(lines)

    print("\n" + summary)

    (OUTPUT_DIR / "flaky_summary.txt").write_text(
        summary,
        encoding="utf-8",
    )

    print("Experiment completed.")
    print(f"Results saved to: {OUTPUT_DIR}")
    print("Application source files were not modified.")


if __name__ == "__main__":
    main()
