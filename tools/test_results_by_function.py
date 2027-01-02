"""Run every hand-written test case and record its expected and actual result.

The brief asks for "all the test cases and the test results (whether it passed
or failed)" and which test cases are for which functions. This script runs each
test case on its own, records the values compared by its assertions (expected
and actual), and writes docs/test_results_by_function.md: one table per user
story, one row per test case. Pynguin-generated tests are run too and
summarised per member.

Usage:  python tools/test_results_by_function.py
"""

import datetime
import os
import sys
import unittest
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from test_case_index import TECHNIQUES, collect  # noqa: E402

RECORD = []


def short(value, limit=48):
    text = value.__name__ if isinstance(value, type) else repr(value)
    text = text.replace("|", "/").replace("\n", " ")
    return text if len(text) <= limit else text[:limit - 3] + "..."


def install_recorders():
    """Wrap the assertion methods so each one records (expected, actual)."""
    case = unittest.TestCase
    originals = {}

    def wrap(name, describe):
        original = getattr(case, name)
        originals[name] = original

        def recorder(self, *args, **kwargs):
            entry = describe(*args)
            if entry is not None:
                RECORD.append(entry)
            return original(self, *args, **kwargs)
        setattr(case, name, recorder)

    wrap("assertEqual", lambda first, second, *r: (short(second), short(first)))
    wrap("assertAlmostEqual", lambda first, second, *r: ("~" + short(second), short(first)))
    wrap("assertTrue", lambda expr, *r: ("True", short(bool(expr))))
    wrap("assertFalse", lambda expr, *r: ("False", short(bool(expr))))
    wrap("assertIsNone", lambda obj, *r: ("None", short(obj)))
    wrap("assertIn", lambda member, container, *r: ("contains " + short(member, 30),
                                                     "found" if member in container else "missing"))
    wrap("assertNotIn", lambda member, container, *r: ("excludes " + short(member, 30),
                                                        "missing" if member not in container else "found"))

    original_raises = case.assertRaises

    def raises(self, expected, *args, **kwargs):
        name = getattr(expected, "__name__", str(expected))
        if args:  # assertRaises(Error, function, *arguments)
            try:
                args[0](*args[1:], **kwargs)
                RECORD.append((name, "no exception"))
            except Exception as error:  # noqa - recorded, then checked again below
                RECORD.append((name, type(error).__name__))
            return original_raises(self, expected, *args, **kwargs)
        context = original_raises(self, expected, **kwargs)
        exit_original = type(context).__exit__

        class Recorded(type(context)):
            def __exit__(inner, exc_type, exc, tb):
                RECORD.append((name, exc_type.__name__ if exc_type else "no exception"))
                return exit_original(inner, exc_type, exc, tb)
        context.__class__ = Recorded
        return context
    case.assertRaises = raises


def run_one(test):
    """Run one test case; return (result, expected, actual, checks)."""
    del RECORD[:]
    result = unittest.TestResult()
    test.run(result)
    if result.failures or result.errors:
        outcome = "FAIL"
    elif result.skipped:
        outcome = "SKIP"
    elif result.expectedFailures:
        outcome = "PASS (expected failure)"
    else:
        outcome = "PASS"
    if RECORD:
        expected, actual = RECORD[0]
    else:
        expected, actual = "-", "-"
    return outcome, expected, actual, len(RECORD)


def main():
    install_recorders()
    stories, index, generated, total = collect()
    story_of = {s["function"].split("::")[-1]: s["id"] for s in stories}
    counts = defaultdict(lambda: defaultdict(int))
    lines = []
    for member, functions in index.items():
        lines.append("\n## {}\n".format(member))
        for function in sorted(functions, key=lambda f: story_of.get(f, "US-99")):
            groups = functions[function]
            rows = []
            passed = failed = 0
            for _, technique in TECHNIQUES:
                for (tech, _, _), tests in groups.items():
                    if tech != technique:
                        continue
                    for name, test in tests:
                        outcome, expected, actual, checks = run_one(test)
                        if outcome.startswith("PASS"):
                            passed += 1
                        else:
                            failed += 1
                        doc = (test.shortDescription() or "").replace("|", "/")
                        if len(doc) > 70:
                            doc = doc[:67] + "..."
                        extra = " (+{} more checks)".format(checks - 1) if checks > 1 else ""
                        rows.append("| {} | `{}` | {} | {} | {}{} | {} |".format(
                            technique.replace("_", " "), name, doc or "-", expected, actual, extra,
                            outcome))
            counts[member]["passed"] += passed
            counts[member]["failed"] += failed
            lines.append("\n### {} `{}` - {} test cases: {} passed, {} failed\n".format(
                story_of.get(function, ""), function, passed + failed, passed, failed))
            lines.append("| Technique | Test case | What it checks | Expected | Actual | Result |")
            lines.append("|---|---|---|---|---|---|")
            lines.extend(rows)
        generated_rows = [(k, n) for k, n in generated.items() if k[0] == member]
        if generated_rows:
            loader = unittest.TestLoader()
            lines.append("\n### Pynguin-generated tests ({}, whole class)\n".format(member))
            lines.append("| File | Test cases | Passed | Failed |")
            lines.append("|---|---|---|---|")
            for (m, technique, module_file, package), n in generated_rows:
                module = module_file[:-3].replace("/", ".")
                result = unittest.TestResult()
                loader.loadTestsFromName(module).run(result)
                bad = len(result.failures) + len(result.errors)
                counts[member]["passed"] += result.testsRun - bad
                counts[member]["failed"] += bad
                lines.append("| `{}` | {} | {} | {} |".format(module_file, result.testsRun,
                                                            result.testsRun - bad, bad))
    summary = ["# Test results by function\n",
               "Every test case of every user story with the result of running it: what it checks, "
               "the expected and the actual value of its first assertion (the number of further "
               "checks is shown) and whether it passed. Generated by "
               "`python tools/test_results_by_function.py` on {}.\n".format(
                   datetime.date.today().isoformat()),
               "| Member | Test cases | Passed | Failed |", "|---|---|---|---|"]
    for member in index:
        c = counts[member]
        summary.append("| {} | {} | {} | {} |".format(member, c["passed"] + c["failed"],
                                                      c["passed"], c["failed"]))
    all_passed = sum(c["passed"] for c in counts.values())
    all_failed = sum(c["failed"] for c in counts.values())
    summary.append("| **All** | **{}** | **{}** | **{}** |".format(all_passed + all_failed,
                                                                 all_passed, all_failed))
    with open(os.path.join(ROOT, "docs", "test_results_by_function.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(summary + lines) + "\n")
    print("Wrote docs/test_results_by_function.md: {} passed, {} failed".format(all_passed, all_failed))


if __name__ == "__main__":
    main()
