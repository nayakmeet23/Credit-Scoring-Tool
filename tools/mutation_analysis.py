"""Mutation analysis of our own test suite (Lecture 10).

For one member's module the tool makes mutants of every user story method
with the classic operators from the lecture:

    AOR  arithmetic operator replacement   a + b  ->  a - b, a * b, ...
    ROR  relational operator replacement   a < b  ->  a <= b, a > b, ...
    COR  conditional operator replacement  a and b  ->  a or b
    UOI  unary operator insertion          if x:  ->  if not x:
    CR   constant replacement              18  ->  17 / 19, 0.5 -> 0.0

Each mutant replaces the method's code in memory (no file is changed), and
the member's test cases that call that method are run against it. A mutant
is "killed" when at least one of those tests fails, otherwise it is "live".

    mutation score = killed / (total - equivalent)

Live mutants are listed in the report so they can be checked by hand: each
one is either an equivalent mutant (same behaviour as the original) or a
sign that a test is missing. Tests written to kill live mutants are in
<member>/test/whitebox/mutation_testing/.

    python tools/mutation_analysis.py                 # all members
    python tools/mutation_analysis.py --member kdn5   # one member
    python tools/mutation_analysis.py --exclude-package mutation_testing  # score before the new tests

Writes reports/mutation_analysis.md and reports/mutation_analysis.json.
"""

import argparse
import ast
import copy
import importlib
import io
import json
import os
import signal
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

MEMBERS = {
    "mkn12": ("credit_scoring.applicant", "ApplicantManager"),
    "kdn5": ("credit_scoring.credit_history", "CreditHistoryScorer"),
    "sk1188": ("credit_scoring.affordability", "AffordabilityCalculator"),
    "sdgc1": ("credit_scoring.decision", "LendingDecisionEngine"),
}

AOR = {ast.Add: [ast.Sub, ast.Mult], ast.Sub: [ast.Add, ast.Mult], ast.Mult: [ast.Div, ast.Add],
       ast.Div: [ast.Mult, ast.FloorDiv], ast.FloorDiv: [ast.Div], ast.Mod: [ast.Mult],
       ast.Pow: [ast.Mult]}
ROR = {ast.Lt: [ast.LtE, ast.Gt], ast.LtE: [ast.Lt, ast.GtE], ast.Gt: [ast.GtE, ast.Lt],
       ast.GtE: [ast.Gt, ast.LtE], ast.Eq: [ast.NotEq], ast.NotEq: [ast.Eq],
       ast.In: [ast.NotIn], ast.NotIn: [ast.In], ast.Is: [ast.IsNot], ast.IsNot: [ast.Is]}
SYMBOL = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "//",
          ast.Mod: "%", ast.Pow: "**", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=",
          ast.Eq: "==", ast.NotEq: "!=", ast.In: "in", ast.NotIn: "not in", ast.Is: "is",
          ast.IsNot: "is not", ast.And: "and", ast.Or: "or"}


class Mutant(object):
    def __init__(self, number, function, line, operator, description, apply):
        self.number = number
        self.function = function
        self.line = line
        self.operator = operator
        self.description = description
        self.apply = apply  # callable(node) mutating a copy of the function node
        self.status = None
        self.killed_by = None


def find_mutants(function_node):
    """List the mutation sites of one method as Mutant objects (no number yet)."""
    sites = []
    nodes = list(ast.walk(function_node))
    docstring = None
    if function_node.body and isinstance(function_node.body[0], ast.Expr) and \
            isinstance(function_node.body[0].value, ast.Constant):
        docstring = function_node.body[0].value
    for index, node in enumerate(nodes):
        if isinstance(node, ast.BinOp) and type(node.op) in AOR:
            for new in AOR[type(node.op)]:
                sites.append((node.lineno, "AOR", "{} -> {}".format(SYMBOL[type(node.op)], SYMBOL[new]),
                              index, ("binop", new)))
        elif isinstance(node, ast.AugAssign) and type(node.op) in AOR:
            for new in AOR[type(node.op)][:1]:
                sites.append((node.lineno, "AOR", "{}= -> {}=".format(SYMBOL[type(node.op)], SYMBOL[new]),
                              index, ("augassign", new)))
        elif isinstance(node, ast.Compare):
            for position, op in enumerate(node.ops):
                for new in ROR.get(type(op), []):
                    sites.append((node.lineno, "ROR", "{} -> {}".format(SYMBOL[type(op)], SYMBOL[new]),
                                  index, ("compare", position, new)))
        elif isinstance(node, ast.BoolOp):
            new = ast.Or if isinstance(node.op, ast.And) else ast.And
            sites.append((node.lineno, "COR", "{} -> {}".format(SYMBOL[type(node.op)], SYMBOL[new]),
                          index, ("boolop", new)))
        elif isinstance(node, (ast.If, ast.While)):
            sites.append((node.lineno, "UOI", "condition -> not (condition)", index, ("negate",)))
        elif isinstance(node, ast.Constant) and node is not docstring and \
                isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            value = node.value
            replacements = [value + 1, value - 1] if isinstance(value, int) else [0.0, value * 2]
            for new in replacements:
                if new != value:
                    sites.append((node.lineno, "CR", "{!r} -> {!r}".format(value, new), index, ("const", new)))
    return sites


def apply_site(function_node, index, action):
    node = list(ast.walk(function_node))[index]
    kind = action[0]
    if kind == "binop" or kind == "augassign":
        node.op = action[1]()
    elif kind == "compare":
        node.ops[action[1]] = action[2]()
    elif kind == "boolop":
        node.op = action[1]()
    elif kind == "negate":
        node.test = ast.UnaryOp(op=ast.Not(), operand=node.test)
    elif kind == "const":
        node.value = action[1]


class Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise Timeout()


def iter_tests(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            for test in iter_tests(item):
                yield test
        else:
            yield test_or_none(item)


def test_or_none(item):
    return item


def map_tests_to_functions(tests, codes):
    """Run every test once and record which story methods it calls."""
    calls = {}
    current = [None]

    def tracer(frame, event, arg):
        if event == "call" and frame.f_code in codes:
            calls.setdefault(current[0], set()).add(codes[frame.f_code])
        return None

    previous = sys.gettrace()  # e.g. coverage.py's tracer when run under coverage
    for test in tests:
        current[0] = test.id()
        sys.settrace(tracer)
        try:
            test.run(unittest.TestResult())
        finally:
            sys.settrace(previous)
    return calls


def run_tests(tests):
    """Return the id of the first failing test, or None when all pass."""
    for test in tests:
        result = unittest.TestResult()
        signal.alarm(5)
        try:
            test.run(result)
        except Timeout:
            return test.id() + " (timeout)"
        finally:
            signal.alarm(0)
        if result.failures or result.errors or result.unexpectedSuccesses:
            return test.id()
    return None


def analyse(member, exclude_packages):
    module_name, class_name = MEMBERS[member]
    module = importlib.import_module(module_name)
    klass = getattr(module, class_name)
    path = module.__file__
    with open(path, encoding="utf-8") as handle:
        source = handle.read()
    tree = ast.parse(source, path)
    class_node = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name][0]
    methods = [n for n in class_node.body if isinstance(n, ast.FunctionDef)]
    functions = {m.name: getattr(klass, m.name) for m in methods}
    codes = {f.__code__: name for name, f in functions.items()}

    loader = unittest.defaultTestLoader
    suite = loader.discover(os.path.join(ROOT, member, "test"), top_level_dir=ROOT)
    tests = [t for t in iter_tests(suite)
             if not any(".{}.".format(p) in t.id() for p in exclude_packages)]
    previous_folder = os.getcwd()
    calls = map_tests_to_functions(tests, codes)
    os.chdir(previous_folder)
    tests_for = {name: [t for t in tests if name in calls.get(t.id(), ())] for name in functions}

    signal.signal(signal.SIGALRM, _alarm)
    for name, selected in tests_for.items():  # the original code must pass first
        failing = run_tests(selected)
        os.chdir(previous_folder)
        if failing:
            raise SystemExit("{}: {} fails on the original code".format(name, failing))

    mutants = []
    for method in methods:
        for line, operator, description, index, action in find_mutants(method):
            mutants.append(Mutant(len(mutants) + 1, method.name, line, operator, description,
                                  (method, index, action)))

    signal.signal(signal.SIGALRM, _alarm)
    for mutant in mutants:
        method, index, action = mutant.apply
        mutated = copy.deepcopy(method)
        apply_site(mutated, index, action)
        mutated.decorator_list = []
        wrapper = ast.Module(body=[mutated], type_ignores=[])
        ast.fix_missing_locations(wrapper)
        namespace = dict(vars(module))
        exec(compile(wrapper, path, "exec"), namespace)
        function = functions[method.name]
        original = function.__code__
        function.__code__ = namespace[method.name].__code__
        stdout, sys.stdout = sys.stdout, io.StringIO()
        try:
            failing = run_tests(tests_for[method.name])
        finally:
            sys.stdout = stdout
            function.__code__ = original
            os.chdir(previous_folder)
        mutant.status = "killed" if failing else "live"
        mutant.killed_by = failing
    return mutants, tests_for


def write_reports(results):
    lines = ["# Mutation analysis of our test suite\n",
             "Generated by `python tools/mutation_analysis.py`. Operators: AOR, ROR, COR, UOI, CR "
             "(Lecture 10). Each mutant is run against the member's tests that call the mutated method; "
             "it is killed when one of them fails.\n",
             "| Member | Mutants | Killed | Live | Equivalent (checked by hand) | Mutation score |",
             "|---|---|---|---|---|---|"]
    data = {}
    for member, (mutants, equivalent) in results.items():
        killed = sum(1 for m in mutants if m.status == "killed")
        live = [m for m in mutants if m.status == "live"]
        eq = [m for m in live if (m.function, m.line, m.operator, m.description) in equivalent]
        score = killed / float(len(mutants) - len(eq)) if len(mutants) > len(eq) else 1.0
        lines.append("| {} | {} | {} | {} | {} | {:.1%} |".format(
            member, len(mutants), killed, len(live), len(eq), score))
        data[member] = {"mutants": len(mutants), "killed": killed, "live": len(live),
                        "equivalent": len(eq), "score": round(score, 4),
                        "by_operator": {}, "live_mutants": []}
        for m in mutants:
            entry = data[member]["by_operator"].setdefault(m.operator, [0, 0])
            entry[0] += 1
            entry[1] += m.status == "killed"
        for m in live:
            data[member]["live_mutants"].append({
                "id": m.number, "function": m.function, "line": m.line, "operator": m.operator,
                "change": m.description,
                "equivalent": (m.function, m.line, m.operator, m.description) in equivalent,
                "reason": equivalent.get((m.function, m.line, m.operator, m.description), "")})
    for member, info in data.items():
        lines.append("\n## {}\n".format(member))
        lines.append("By operator (killed / total): " + ", ".join(
            "{} {}/{}".format(op, k, t) for op, (t, k) in sorted(info["by_operator"].items())) + "\n")
        if info["live_mutants"]:
            lines.append("| Mutant | Function | Line | Operator | Change | Equivalent? |")
            lines.append("|---|---|---|---|---|---|")
            for m in info["live_mutants"]:
                lines.append("| M{} | {} | {} | {} | `{}` | {} |".format(
                    m["id"], m["function"], m["line"], m["operator"], m["change"].replace("|", "\\|"),
                    ("yes - " + m["reason"]) if m["equivalent"] else "no - needs a test"))
        else:
            lines.append("No live mutants.")
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "mutation_analysis.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    with open(os.path.join(ROOT, "reports", "mutation_analysis.json"), "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
    return data


def load_equivalent():
    """Equivalent mutants confirmed by hand: tools/equivalent_mutants/<member>.json."""
    folder = os.path.join(ROOT, "tools", "equivalent_mutants")
    found = {}
    if not os.path.isdir(folder):
        return found
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            items = json.load(handle)
        found[name[:-5]] = {(i["function"], i["line"], i["operator"], i["change"]): i["reason"] for i in items}
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--member", choices=sorted(MEMBERS))
    parser.add_argument("--exclude-package", action="append", default=[],
                        help="leave a technique package out (e.g. mutation_testing)")
    args = parser.parse_args()
    equivalent = load_equivalent()
    results = {}
    for member in ([args.member] if args.member else list(MEMBERS)):
        mutants, _ = analyse(member, args.exclude_package)
        results[member] = (mutants, equivalent.get(member, {}))
        killed = sum(1 for m in mutants if m.status == "killed")
        print("{}: {} mutants, {} killed, {} live".format(member, len(mutants), killed, len(mutants) - killed))
    data = write_reports(results)
    for member, info in data.items():
        print("{}: mutation score {:.1%}".format(member, info["score"]))


if __name__ == "__main__":
    main()
