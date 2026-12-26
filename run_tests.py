"""Run every test package separately and measure its coverage.

For each member and each technique this runs
    coverage run --branch --include=<member's module> -m unittest discover
on that package alone, so the coverage reported belongs to that technique.

Usage:
    python run_tests.py                       # everything
    python run_tests.py --member mkn12        # one member
    python run_tests.py --technique branch_testing
    python run_tests.py --html                # also write HTML coverage reports

Results are printed as a table and saved to reports/test_results.md and
reports/test_results.json (and reports/html/<member>_<technique>/ with --html).
Needs: pip install coverage   (tests still run without it, but no coverage)
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
REPORTS = os.path.join(ROOT, "reports")

MEMBERS = {
    "mkn12": ("Meet Nayak", "credit_scoring/applicant.py"),
    "kdn5": ("Kashish Nihlani", "credit_scoring/credit_history.py"),
    "sk1188": ("Shivleela Kadamanchi", "credit_scoring/affordability.py"),
    "sdgc1": ("Sai Deekshith Goud Chenagani", "credit_scoring/decision.py"),
}
TECHNIQUES = [
    ("blackbox", "equivalence_partitioning"),
    ("blackbox", "boundary_value_analysis"),
    ("blackbox", "category_partition"),
    ("blackbox", "random_testing"),
    ("whitebox", "statement_testing"),
    ("whitebox", "branch_testing"),
    ("whitebox", "condition_testing"),
    ("whitebox", "loop_testing"),
    ("whitebox", "mutation_testing"),
    ("whitebox", "symbolic_execution"),
    ("whitebox", "concolic_testing"),
]


def _remove(path):
    """Delete a temporary coverage file; never fail the run if that is not allowed."""
    try:
        if os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def coverage_available():
    try:
        import coverage  # noqa: F401
        return True
    except ImportError:
        return False


def run_package(member, kind, technique, with_coverage, html):
    package = os.path.join(member, "test", kind, technique)
    module = MEMBERS[member][1]
    data_file = os.path.join(tempfile.gettempdir(), ".coverage_cst_{}_{}".format(member, technique))
    env = dict(os.environ, COVERAGE_FILE=data_file)
    discover = ["-m", "unittest", "discover", "-s", package, "-t", "."]
    if with_coverage:
        command = [sys.executable, "-m", "coverage", "run", "--branch",
                   "--include=" + module] + discover
    else:
        command = [sys.executable] + discover
    process = subprocess.run(command, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, universal_newlines=True)
    output = process.stdout
    ran = re.search(r"Ran (\d+) test", output)
    failures = re.search(r"(?<!expected )failures=(\d+)", output)
    errors = re.search(r"errors=(\d+)", output)
    unexpected = re.search(r"unexpected successes=(\d+)", output)
    result = {
        "member": member, "kind": kind, "technique": technique, "module": module,
        "tests": int(ran.group(1)) if ran else 0,
        "failed": (int(failures.group(1)) if failures else 0)
                  + (int(errors.group(1)) if errors else 0)
                  + (int(unexpected.group(1)) if unexpected else 0),
        "statement_cov": None, "branch_cov": None, "total_cov": None,
        "output": output,
    }
    result["passed"] = result["tests"] - result["failed"]
    if with_coverage:
        json_file = data_file + ".json"
        subprocess.run([sys.executable, "-m", "coverage", "json", "-o", json_file, "-q"],
                       cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if os.path.exists(json_file):
            with open(json_file, encoding="utf-8") as handle:
                report = json.load(handle)
            totals = report["totals"]
            statements = totals["num_statements"] or 1
            branches = totals.get("num_branches") or 1
            result["statement_cov"] = round(100.0 * totals["covered_lines"] / statements, 1)
            result["branch_cov"] = round(100.0 * totals.get("covered_branches", 0) / branches, 1)
            result["total_cov"] = round(totals["percent_covered"], 1)
            result["scope"] = "whole class"
            if technique in SCOPED:
                scoped = scoped_coverage(report, module, SCOPED[technique])
                if scoped:
                    result["class_total_cov"] = result["total_cov"]
                    (result["statement_cov"], result["branch_cov"], result["total_cov"],
                     result["scope"]) = scoped
            _remove(json_file)
        if html:
            subprocess.run([sys.executable, "-m", "coverage", "html", "-q", "-d",
                            os.path.join(REPORTS, "html", "{}_{}".format(member, technique))],
                           cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        _remove(data_file)
    return result


# Loop testing only targets the methods that contain a loop, so its coverage is
# measured on those methods (the whole-class figure is kept as class_total_cov).
SCOPED = {"loop_testing": "methods with a loop"}


def scoped_coverage(report, module, label):
    """Statement/branch/total coverage restricted to the methods that contain a loop."""
    import ast
    data = None
    for name, entry in report["files"].items():
        if name.replace(os.sep, "/").endswith(module):
            data = entry
    if data is None:
        return None
    with open(os.path.join(ROOT, module), encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    spans, names = [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and any(
                isinstance(n, (ast.For, ast.While)) for n in ast.walk(node)):
            spans.append((node.lineno, node.end_lineno))
            names.append(node.name)
    if not spans:
        return None
    inside = lambda line: any(a <= line <= b for a, b in spans)
    hit = [l for l in data["executed_lines"] if inside(l)]
    miss = [l for l in data["missing_lines"] if inside(l)]
    bhit = [b for b in data.get("executed_branches", []) if inside(b[0])]
    bmiss = [b for b in data.get("missing_branches", []) if inside(b[0])]
    statements = len(hit) + len(miss) or 1
    branches = len(bhit) + len(bmiss)
    statement = 100.0 * len(hit) / statements
    branch = 100.0 * len(bhit) / branches if branches else 100.0
    total = 100.0 * (len(hit) + len(bhit)) / ((len(hit) + len(miss) + branches) or 1)
    return round(statement, 1), round(branch, 1), round(total, 1), "{}: {}".format(label, ", ".join(names))


def fmt(value):
    return "-" if value is None else "{:.1f}%".format(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--member", choices=sorted(MEMBERS))
    parser.add_argument("--technique", choices=[t for _, t in TECHNIQUES])
    parser.add_argument("--html", action="store_true", help="write HTML coverage reports")
    parser.add_argument("--verbose", action="store_true", help="print unittest output")
    args = parser.parse_args()

    os.makedirs(REPORTS, exist_ok=True)
    with_coverage = coverage_available()
    if not with_coverage:
        print("coverage.py is not installed - running tests without coverage.")
        print("Install it with:  python -m pip install coverage\n")

    results = []
    for member in MEMBERS:
        if args.member and member != args.member:
            continue
        for kind, technique in TECHNIQUES:
            if args.technique and technique != args.technique:
                continue
            result = run_package(member, kind, technique, with_coverage, args.html)
            results.append(result)
            status = ("OK" if result["tests"] else "NO TESTS YET") if result["failed"] == 0 else "FAILED"
            print("{:<7} {:<9} {:<25} {:>4} tests  {:<6}  stmt {:>6}  branch {:>6}  total {:>6}".format(
                member, kind, technique, result["tests"], status, fmt(result["statement_cov"]),
                fmt(result["branch_cov"]), fmt(result["total_cov"])))
            if args.verbose or status != "OK":
                print(result["output"])

    total_tests = sum(r["tests"] for r in results)
    total_failed = sum(r["failed"] for r in results)
    print("\n{} test packages, {} tests, {} passed, {} failed".format(
        len(results), total_tests, total_tests - total_failed, total_failed))

    lines = ["# Test results\n", "Generated by `python run_tests.py`.\n",
             "| Member | Type | Technique | Module | Tests | Passed | Failed | Statement cov. "
             "| Branch cov. | Total cov. | Measured on |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["member"], r["kind"], r["technique"], r["module"], r["tests"], r["passed"],
            r["failed"], fmt(r["statement_cov"]), fmt(r["branch_cov"]), fmt(r["total_cov"]),
            r.get("scope", "-") + (" (whole class {})".format(fmt(r["class_total_cov"]))
                                   if r.get("class_total_cov") is not None else "")))
    lines.append("\n**Total:** {} tests, {} passed, {} failed.\n".format(
        total_tests, total_tests - total_failed, total_failed))
    with open(os.path.join(REPORTS, "test_results.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    with open(os.path.join(REPORTS, "test_results.json"), "w", encoding="utf-8") as handle:
        json.dump([{k: v for k, v in r.items() if k != "output"} for r in results], handle,
                  indent=2)
    return 1 if total_failed else 0


if __name__ == "__main__":
    sys.exit(main())
