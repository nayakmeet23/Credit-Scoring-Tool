"""Support code for concolic (CONCrete + symbOLIC) testing.

How we apply concolic testing (see the report, Research Component):

1. Run the function on a concrete (often random) starting input.
2. While it runs, record the path it takes. Here the path is recorded with
   sys.settrace: every bytecode instruction executed inside the function is
   logged, so two inputs that take different branches - including different
   short-circuit parts of "and"/"or" conditions - give different path
   signatures.
3. Write down the path condition of that run, negate its last
   not-yet-negated predicate and solve the new condition for the next input.
4. Repeat until every feasible path has been explored.

ConcolicStep stores one iteration. explore() runs all iterations, checks
each result against the specification and checks that every iteration
really discovered a new path (otherwise the negation/solving was wrong).

The traced run and the checked run are separate calls, so the tracer does
not interfere with coverage measurement.
"""

import sys


class ConcolicStep(object):
    """One concolic iteration."""

    def __init__(self, inputs, expected, path_condition, negated=""):
        """
        inputs         - tuple of concrete arguments (or a zero-argument
                         function that builds fresh arguments, for functions
                         that change their arguments or files)
        expected       - expected result or exception class
        path_condition - path condition observed for this run
        negated        - the predicate negated to produce the NEXT input
        """
        self.inputs = inputs
        self.expected = expected
        self.path_condition = path_condition
        self.negated = negated

    def arguments(self):
        if callable(self.inputs):
            return self.inputs()
        return self.inputs


def trace_path(function, *arguments):
    """Run function once and return the tuple of bytecode offsets it executed."""
    code = function.__code__
    offsets = []

    def local_tracer(frame, event, arg):
        # Re-enable opcode events on every event: on Python 3.12+ setting it
        # only in the "call" event is ignored the first time a function runs.
        frame.f_trace_opcodes = True
        if event == "opcode":
            offsets.append(frame.f_lasti)
        return local_tracer

    def global_tracer(frame, event, arg):
        if frame.f_code is code:
            frame.f_trace_opcodes = True
            return local_tracer
        return None

    previous = sys.gettrace()
    sys.settrace(global_tracer)
    try:
        function(*arguments)
    except Exception:
        pass
    finally:
        sys.settrace(previous)
    return tuple(offsets)


def _is_exception(expected):
    return isinstance(expected, type) and issubclass(expected, BaseException)


def explore(test_case, function, steps):
    """Run every concolic step and return the number of distinct paths found."""
    seen = []
    for number, step in enumerate(steps, 1):
        signature = trace_path(function, *step.arguments())
        test_case.assertNotIn(
            signature, seen,
            "Iteration {} ({}) did not reach a new path".format(number, step.path_condition))
        seen.append(signature)
        if _is_exception(step.expected):
            with test_case.assertRaises(step.expected):
                function(*step.arguments())
        else:
            result = function(*step.arguments())
            if isinstance(step.expected, float):
                test_case.assertAlmostEqual(result, step.expected, places=2)
            else:
                test_case.assertEqual(result, step.expected)
    return len(seen)
