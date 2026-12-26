"""Support code for loop testing (Lab 9).

A simple loop with at most n passes is tested by skipping it (0 passes), one
pass, two passes, a typical number m of passes, and n - 1, n and n + 1
passes where a maximum exists. A loop over a fixed number of items cannot be
skipped, so it is tested by leaving it early in each pass instead.

loop_cases() runs the function once under sys.settrace and counts how many
times the first statement of the loop body runs, so each test proves the
number of passes it claims. The function is then run again normally for the
result (sys.settrace would otherwise hide that run from coverage.py).
"""

import ast
import copy
import inspect
import sys
import textwrap


def loop_body_lines(function):
    """Absolute line numbers of the first body statement of each for / while loop."""
    source = textwrap.dedent(inspect.getsource(function))
    offset = function.__code__.co_firstlineno - 1
    loops = sorted((n.lineno, n.body[0].lineno) for n in ast.walk(ast.parse(source))
                   if isinstance(n, (ast.For, ast.While)))
    return [body + offset for _, body in loops]


def count_passes(function, arguments, loop=1):
    """Run function(*arguments) and return how many passes its loop made."""
    target = function.__code__
    body_line = loop_body_lines(function)[loop - 1]
    passes = [0]

    def local_tracer(frame, event, arg):
        if event == "line" and frame.f_lineno == body_line:
            passes[0] += 1
        return local_tracer

    def global_tracer(frame, event, arg):
        return local_tracer if event == "call" and frame.f_code is target else None

    previous = sys.gettrace()
    sys.settrace(global_tracer)
    try:
        function(*arguments)
    except Exception:  # noqa - only the number of passes matters here
        pass
    finally:
        sys.settrace(previous)
    return passes[0]


def loop_cases(function, rows, loop=1):
    """Class decorator: one test per row (label, arguments, passes, expected).

    arguments may be a tuple or a callable returning a fresh tuple.
    """

    def decorate(test_class):
        for label, arguments, passes, expected in rows:
            def test(self, arguments=arguments, passes=passes, expected=expected):
                fresh = (lambda: arguments()) if callable(arguments) else (lambda: copy.deepcopy(arguments))
                self.assertEqual(count_passes(function, fresh(), loop), passes,
                                 "wrong number of loop passes")
                if isinstance(expected, type) and issubclass(expected, BaseException):
                    with self.assertRaises(expected):
                        function(*fresh())
                elif isinstance(expected, float):
                    self.assertAlmostEqual(function(*fresh()), expected, places=2)
                else:
                    self.assertEqual(function(*fresh()), expected)

            test.__name__ = "test_{}_{}".format(function.__name__, label)
            test.__doc__ = "{}: {} pass(es) -> {}".format(
                label, passes, getattr(expected, "__name__", repr(expected)))
            setattr(test_class, test.__name__, test)
        return test_class

    return decorate
