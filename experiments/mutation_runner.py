
import argparse
import csv
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

MUTANTS = [
    (
        "M01", "pricing.py", "Relational",
        "subtotal >= 10000",
        "subtotal > 10000",
    ),
    (
        "M02", "pricing.py", "Relational",
        "subtotal >= 15000",
        "subtotal > 15000",
    ),
    (
        "M03", "pricing.py", "Relational",
        "def discount_rate(subtotal, premium, coupon):\n    if subtotal < 0:",
        "def discount_rate(subtotal, premium, coupon):\n    if subtotal <= 0:",
    ),
    (
        "M04", "pricing.py", "Constant",
        "return 15\n",
        "return 10\n",
    ),
    (
        "M05", "pricing.py", "Constant",
        "return 10\n",
        "return 5\n",
    ),
    (
        "M06", "pricing.py", "Constant",
        "return 5\n",
        "return 0\n",
    ),
    (
        "M07", "pricing.py", "Constant",
        "return 500\n",
        "return 1000\n",
    ),
    (
        "M08", "pricing.py", "Constant",
        "return 1500\n",
        "return 1000\n",
    ),
    (
        "M09", "pricing.py", "Logical",
        "premium and subtotal >= 10000",
        "premium or subtotal >= 10000",
    ),
    (
        "M10", "pricing.py", "Arithmetic",
        "subtotal - discount",
        "subtotal + discount",
    ),
    (
        "M11", "orders.py", "Relational",
        "quantity > self.stock[sku]",
        "quantity >= self.stock[sku]",
    ),
    (
        "M12", "orders.py", "Relational",
        "quantity <= 0",
        "quantity < 0",
    ),
    (
        "M13", "orders.py", "Relational",
        "unit_price <= 0",
        "unit_price < 0",
    ),
    (
        "M14", "orders.py", "Arithmetic",
        "self.stock[sku] -= quantity",
        "self.stock[sku] += quantity",
    ),
    (
        "M15", "orders.py", "Arithmetic",
        "self.stock[order['sku']] += order['quantity']",
        "self.stock[order['sku']] -= order['quantity']",
    ),
    (
        "M16", "orders.py", "Condition",
        "def cancel(self, order_id):\n"
        "        order = self.orders[order_id]\n"
        "        if order['status'] != 'PLACED':",
        "def cancel(self, order_id):\n"
        "        order = self.orders[order_id]\n"
        "        if order['status'] == 'CANCELLED':",
    ),
    (
        "M17", "pricing.py", "Logical",
        "shipping_fee(subtotal, premium, express)",
        "shipping_fee(subtotal, premium, express and not coupon)",
    ),
]

SUITES = {
    "starter": ["tests/test_starter.py"],
    "expanded": ["tests"],
}

FIELDS = [
    "mutant_id",
    "file",
    "line",
    "mutation_type",
    "original",
    "modified",
    "suite",
    "outcome",
    "classification",
    "tests_executed",
    "failed_count",
    "killing_tests",
    "return_code",
    "log_file",
]


def create_workspace(workspace):
    """Copy the application and tests into an isolated workspace."""

    ignore = shutil.ignore_patterns(
        "__pycache__", ".pytest_cache", "*.pyc"
    )

    shutil.copytree(
        ROOT / "bookstore",
        workspace / "bookstore",
        ignore=ignore,
    )

    shutil.copytree(
        ROOT / "tests",
        workspace / "tests",
        ignore=ignore,
    )

    shutil.copy2(
        ROOT / "pytest.ini",
        workspace / "pytest.ini",
    )


def read_test_results(xml_path):
    """Read test outcomes from the generated JUnit XML report."""

    tree = ET.parse(xml_path)

    test_cases = tree.findall(".//testcase")

    failures = []
    errors = []
    skipped = []

    for case in test_cases:
        name = case.attrib.get("name", "unknown")
        class_name = case.attrib.get("classname", "")

        test_id = (
            class_name.replace(".", "/") + ".py::" + name
        )

        if case.find("failure") is not None:
            failures.append(test_id)

        if case.find("error") is not None:
            errors.append(test_id)

        if case.find("skipped") is not None:
            skipped.append(test_id)

    return len(test_cases), failures, errors, skipped


def run_suite(
    workspace,
    suite_name,
    experiment_id,
    output_dir,
    expected_count=None,
):
    """Execute one test suite in a fresh Python process."""

    logs_dir = output_dir / "logs"

    log_path = logs_dir / f"{experiment_id}_{suite_name}.txt"
    xml_path = logs_dir / f"{experiment_id}_{suite_name}.xml"

    command = [
        sys.executable,
        "-B",
        "-m",
        "pytest",
        "-v",
        "--tb=short",
        "-p",
        "no:cacheprovider",
        f"--junitxml={xml_path}",
        *SUITES[suite_name],
    ]

    environment = os.environ.copy()

    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

    environment.pop("PYTHONPATH", None)
    environment.pop("PYTEST_ADDOPTS", None)

    result = {
        "outcome": "INVALID",
        "tests_executed": 0,
        "failed_count": 0,
        "killing_tests": "",
        "return_code": "",
        "log_file": str(log_path.relative_to(ROOT)),
    }

    try:
        process = subprocess.run(
            command,
            cwd=workspace,
            env=environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )

        log_path.write_text(
            process.stdout + "\n" + process.stderr,
            encoding="utf-8",
        )

        result["return_code"] = process.returncode

    except subprocess.TimeoutExpired:
        log_path.write_text(
            "Test execution exceeded the 60-second timeout.",
            encoding="utf-8",
        )

        result["outcome"] = "TIMEOUT"

        return result

    if not xml_path.exists():
        return result

    try:
        count, failures, errors, skipped = read_test_results(
            xml_path
        )
    except ET.ParseError:
        return result

    result["tests_executed"] = count
    result["failed_count"] = len(failures)
    result["killing_tests"] = "; ".join(failures)

    if errors or skipped:
        return result

    if expected_count is not None and count != expected_count:
        return result

    if process.returncode == 0 and not failures and count > 0:
        result["outcome"] = "SURVIVED"

    elif process.returncode == 1 and failures:
        result["outcome"] = "KILLED"

    return result


def apply_mutation(workspace, mutant):
    """Apply exactly one source-code replacement."""

    mutant_id, filename, category, original, modified = mutant

    source_path = workspace / "bookstore" / filename

    source = source_path.read_text(encoding="utf-8")

    if mutant_id == "M17":
        # Restrict the replacement to the order_total function.
        original = "return subtotal - discount + " + original
        modified = "return subtotal - discount + " + modified

    occurrences = source.count(original)

    if occurrences != 1:
        raise ValueError(
            f"{mutant_id}: expected one matching expression, "
            f"found {occurrences}"
        )

    original_line = source[:source.index(original)].count("\n") + 1

    original_lines = original.splitlines()
    modified_lines = modified.splitlines()

    for offset, (old_line, new_line) in enumerate(
        zip(original_lines, modified_lines)
    ):
        if old_line != new_line:
            mutation_line = original_line + offset
            original_expression = old_line.strip()
            modified_expression = new_line.strip()
            break
    else:
        raise ValueError(f"{mutant_id}: no effective change")

    mutated_source = source.replace(original, modified, 1)

    compile(mutated_source, str(source_path), "exec")

    source_path.write_text(
        mutated_source,
        encoding="utf-8",
    )

    return {
        "mutant_id": mutant_id,
        "file": f"bookstore/{filename}",
        "line": mutation_line,
        "mutation_type": category,
        "original": original_expression,
        "modified": modified_expression,
    }


def verify_baseline(output_dir):
    """Require both test suites to pass before mutation."""

    print("\nCORRECTED BASELINE VERIFICATION")
    print("-" * 60)

    counts = {}

    with tempfile.TemporaryDirectory() as temp_dir:
        workspace = Path(temp_dir)

        create_workspace(workspace)

        for suite_name in SUITES:
            result = run_suite(
                workspace,
                suite_name,
                "baseline",
                output_dir,
            )

            if result["outcome"] != "SURVIVED":
                raise RuntimeError(
                    f"Baseline verification failed: {suite_name}"
                )

            counts[suite_name] = result["tests_executed"]

            print(
                f"{suite_name.upper():10} "
                f"{counts[suite_name]} tests passed"
            )

    return counts


def write_results(rows, output_dir):
    """Export all mutation results to CSV."""

    results_path = output_dir / "mutation_results.csv"

    with results_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def summarize_results(rows, output_dir):
    """Calculate preliminary mutation scores."""

    summary = [
        "CONTROLLED MUTATION TESTING SUMMARY",
        "=" * 60,
        f"Total designed mutants: {len(MUTANTS)}",
        "",
    ]

    summary_rows = []

    for suite_name in SUITES:
        suite_rows = [
            row for row in rows
            if row["suite"] == suite_name
        ]

        killed = sum(
            row["outcome"] == "KILLED"
            for row in suite_rows
        )

        survived = sum(
            row["outcome"] == "SURVIVED"
            for row in suite_rows
        )

        invalid = sum(
            row["outcome"] == "INVALID"
            for row in suite_rows
        )

        timeout = sum(
            row["outcome"] == "TIMEOUT"
            for row in suite_rows
        )

        denominator = killed + survived

        score = (
            100 * killed / denominator
            if denominator else None
        )

        score_text = (
            f"{score:.2f}%"
            if score is not None else "N/A"
        )

        summary.extend([
            f"SUITE: {suite_name.upper()}",
            f"Killed mutants: {killed}",
            f"Surviving mutants: {survived}",
            f"Invalid mutants: {invalid}",
            f"Timeout mutants: {timeout}",
            f"Preliminary mutation score: {score_text}",
            "",
        ])

        summary_rows.append({
            "suite": suite_name,
            "total_mutants": len(suite_rows),
            "killed": killed,
            "survived": survived,
            "invalid": invalid,
            "timeout": timeout,
            "preliminary_score_percent": (
                f"{score:.2f}"
                if score is not None else ""
            ),
        })

    summary.extend([
        "NOTE:",
        "Surviving mutants require manual equivalence analysis.",
        "Equivalent mutants must be excluded from the final score.",
    ])

    summary_text = "\n".join(summary)

    print("\n" + summary_text)

    (output_dir / "mutation_summary.txt").write_text(
        summary_text,
        encoding="utf-8",
    )

    with (output_dir / "mutation_summary.csv").open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(summary_rows[0].keys()),
        )

        writer.writeheader()
        writer.writerows(summary_rows)


def main():
    parser = argparse.ArgumentParser(
        description="Controlled bookstore mutation testing"
    )

    parser.add_argument(
        "--round",
        default="round1",
        choices=["round1", "round2"],
    )

    args = parser.parse_args()

    output_dir = ROOT / "evidence" / "mutation" / args.round

    if output_dir.exists():
        raise RuntimeError(
            f"Experiment directory already exists: {output_dir}. "
            "Archive it before repeating the experiment."
        )

    (output_dir / "logs").mkdir(
        parents=True,
        exist_ok=False,
    )

    print("=" * 60)
    print("BOOKSTORE CONTROLLED MUTATION TESTING")
    print("=" * 60)

    baseline_counts = verify_baseline(output_dir)

    rows = []

    print("\nMUTATION EXPERIMENTS")
    print("-" * 60)

    print(
        f"{'MUTANT':<10}"
        f"{'STARTER':<15}"
        f"{'EXPANDED':<15}"
    )

    print("-" * 60)

    for mutant in MUTANTS:
        mutant_id, filename, category, original, modified = mutant

        outcomes = []

        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir)

            create_workspace(workspace)

            try:
                metadata = apply_mutation(workspace, mutant)

            except (ValueError, SyntaxError) as error:
                for suite_name in SUITES:
                    rows.append({
                        "mutant_id": mutant_id,
                        "file": f"bookstore/{filename}",
                        "line": "",
                        "mutation_type": category,
                        "original": original,
                        "modified": modified,
                        "suite": suite_name,
                        "outcome": "INVALID",
                        "classification": str(error),
                    })

                    outcomes.append("INVALID")

            else:
                for suite_name in SUITES:
                    result = run_suite(
                        workspace,
                        suite_name,
                        mutant_id,
                        output_dir,
                        baseline_counts[suite_name],
                    )

                    outcome = result["outcome"]

                    classification = {
                        "KILLED": "NON_EQUIVALENT",
                        "SURVIVED": "REQUIRES_REVIEW",
                        "INVALID": "EXECUTION_ERROR",
                        "TIMEOUT": "TIMEOUT",
                    }[outcome]

                    rows.append({
                        **metadata,
                        "suite": suite_name,
                        **result,
                        "classification": classification,
                    })

                    outcomes.append(outcome)

        print(
            f"{mutant_id:<10}"
            f"{outcomes[0]:<15}"
            f"{outcomes[1]:<15}"
        )

        write_results(rows, output_dir)

    summarize_results(rows, output_dir)

    print("\nExperiment completed.")
    print(f"Results directory: {output_dir}")
    print("Original project source files were not modified.")


if __name__ == "__main__":
    main()
