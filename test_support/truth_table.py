"""Support code for condition testing with truth tables (Lab 9).

Condition testing looks at every decision (if / elif / while) that contains
simple conditions joined by "and" / "or". Each simple condition (c1, c2, ...)
can be True or False, so a decision with n conditions has 2^n combinations.
Every combination that can happen gets a test case; combinations that cannot
happen (the conditions contradict each other, or an earlier check in the
function already rejected those inputs) are listed as infeasible together
with the reason.

How a test case proves its combination: the function is run under
sys.settrace. When execution reaches the line of the decision, every simple
condition is evaluated in the function's own variables - all of them, even
the ones Python would skip by short-circuiting - and the resulting T/F
pattern (for example "TFF") is recorded. The test then checks that the
pattern it claims really occurred and that the function returned the
expected value (from a second, normal run, so coverage.py can measure it).

A "?" in a pattern means the condition could not even be evaluated at that
point (for example outward[0] on an empty string).
"""

import ast
import copy
import inspect
import itertools
import sys
import textwrap


class Decision(object):
    """One if / elif / while decision of a function."""

    def __init__(self, number, line, text, conditions):
        self.number = number          # D1, D2, ... in source order
        self.line = line              # absolute line number in the module
        self.text = text              # the whole decision as written
        self.conditions = conditions  # the simple conditions, in order

    @property
    def label(self):
        return "D{}".format(self.number)


def _split(node, source, out):
    """Collect the simple conditions of a boolean expression."""
    if isinstance(node, ast.BoolOp):
        for value in node.values:
            _split(value, source, out)
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not) \
            and isinstance(node.operand, ast.BoolOp):
        _split(node.operand, source, out)
    else:
        out.append(ast.get_source_segment(source, node))


def decisions(function):
    """Return the Decision objects of a function, in source order."""
    code = function.__code__
    source = textwrap.dedent(inspect.getsource(function))
    tree = ast.parse(source)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While)):
            conditions = []
            _split(node.test, source, conditions)
            found.append((node.lineno, ast.get_source_segment(source, node.test), conditions))
    found.sort()
    offset = code.co_firstlineno - 1
    return [Decision(i + 1, line + offset, text, conditions)
            for i, (line, text, conditions) in enumerate(found)]


def _evaluate(condition, frame):
    try:
        return "T" if eval(condition, frame.f_globals, dict(frame.f_locals)) else "F"
    except Exception:  # noqa - the condition cannot be evaluated here
        return "?"


def observe(function, arguments, keyword_arguments=None):
    """Run function(*arguments) and record the pattern seen at each decision.

    Returns (outcome, seen): outcome is the return value or the exception
    class that was raised; seen maps "D1" -> set of patterns such as {"TFF"}.
    """
    target = function.__code__
    table = {d.line: d for d in decisions(function)}
    seen = {d.label: set() for d in table.values()}

    def local_tracer(frame, event, arg):
        if event == "line" and frame.f_lineno in table:
            decision = table[frame.f_lineno]
            seen[decision.label].add("".join(_evaluate(c, frame) for c in decision.conditions))
        return local_tracer

    def global_tracer(frame, event, arg):
        if event == "call" and frame.f_code is target:
            return local_tracer
        return None

    previous = sys.gettrace()
    sys.settrace(global_tracer)
    try:
        outcome = function(*arguments, **(keyword_arguments or {}))
    except Exception as error:  # noqa - the exception type is the outcome
        outcome = type(error)
    finally:
        sys.settrace(previous)
    return outcome, seen


def all_patterns(size):
    return ["".join(p) for p in itertools.product("TF", repeat=size)]


def truth_table(function, decision_label, rows, infeasible=None, setup=None):
    """Class decorator: one test per feasible row of a decision's truth table.

    rows       - (pattern, arguments, expected) tuples; arguments is a tuple
                 (or a callable returning one, for inputs that must be fresh)
    infeasible - {pattern: reason} for combinations that cannot occur
    setup      - optional callable(test_case) run before each row
    A last test checks that rows + infeasible patterns cover all 2^n
    combinations exactly once.
    """
    infeasible = infeasible or {}

    def decorate(test_class):
        decision = [d for d in decisions(function) if d.label == decision_label][0]
        for pattern, arguments, expected in rows:
            def test(self, pattern=pattern, arguments=arguments, expected=expected):
                if setup:
                    setup(self)
                # The traced run uses its own copy of the inputs. sys.settrace
                # replaces coverage.py's tracer for that run, so the function
                # is then run a second time, untraced, for the result (and the
                # coverage measurement).
                args = arguments() if callable(arguments) else copy.deepcopy(arguments)
                _, seen = observe(function, args)
                args = arguments() if callable(arguments) else copy.deepcopy(arguments)
                try:
                    outcome = function(*args)
                except Exception as error:  # noqa - the exception type is the outcome
                    outcome = type(error)
                self.assertIn(pattern, seen[decision_label],
                              "{} {}: expected pattern {} but saw {}".format(
                                  function.__name__, decision_label, pattern,
                                  sorted(seen[decision_label]) or "nothing"))
                if isinstance(expected, type) and issubclass(expected, BaseException):
                    self.assertIs(outcome, expected)
                elif isinstance(expected, float):
                    self.assertAlmostEqual(outcome, expected, places=2)
                else:
                    self.assertEqual(outcome, expected)

            test.__name__ = "test_{}_{}_{}".format(function.__name__, decision_label.lower(), pattern)
            test.__doc__ = "{} {} [{}] = {} -> {}".format(
                decision_label, decision.text, ", ".join(decision.conditions), pattern,
                getattr(expected, "__name__", repr(expected)))
            setattr(test_class, test.__name__, test)

        def test_table_complete(self):
            listed = [r[0] for r in rows if "?" not in r[0]] + list(infeasible)
            self.assertEqual(sorted(listed), sorted(all_patterns(len(decision.conditions))),
                             "truth table rows and infeasible patterns must cover every combination once")
            for pattern, reason in infeasible.items():
                self.assertTrue(reason, "infeasible pattern {} needs a reason".format(pattern))

        test_table_complete.__name__ = "test_{}_{}_table_complete".format(
            function.__name__, decision_label.lower())
        setattr(test_class, test_table_complete.__name__, test_table_complete)
        tables = dict(getattr(test_class, "truth_tables", {}))
        tables[decision_label] = (decision, rows, infeasible)
        test_class.truth_tables = tables
        return test_class

    return decorate
