"""Table-driven test cases.

The @cases decorator turns a table of test cases into separate unittest
test methods, so every case shows up (and passes or fails) on its own in
PyCharm and on the command line.

    @cases(validate_applicant_age, [
        # name           arguments   expected result
        ("ec1_valid",    (30, 10),   "VALID"),
        ("ec4_negative", (-1, 10),   ValueError),
    ])
    class TestValidateApplicantAge(unittest.TestCase):
        pass

Arguments can also be a zero-argument function that builds them (useful
when each test needs a fresh registry or file).
"""


def _is_exception(expected):
    return isinstance(expected, type) and issubclass(expected, BaseException)


def check_result(test_case, function, arguments, expected):
    """Call function(*arguments) and compare with the expected result."""
    if callable(arguments):
        arguments = arguments()
    if _is_exception(expected):
        with test_case.assertRaises(expected):
            function(*arguments)
        return
    actual = function(*arguments)
    if isinstance(expected, float) and isinstance(actual, (int, float)):
        test_case.assertAlmostEqual(actual, expected, places=2,
                                    msg="{}{} expected {} got {}".format(
                                        function.__name__, arguments, expected, actual))
    else:
        test_case.assertEqual(actual, expected,
                              "{}{} expected {!r} got {!r}".format(
                                  function.__name__, arguments, expected, actual))


def cases(function, table):
    """Class decorator that adds one test method per row of the table."""

    def decorate(test_class):
        for name, arguments, expected in table:
            def test(self, arguments=arguments, expected=expected):
                check_result(self, function, arguments, expected)

            shown = "<built>" if callable(arguments) else repr(arguments)
            test.__doc__ = "{}{} -> {}".format(
                function.__name__, shown,
                expected.__name__ if _is_exception(expected) else repr(expected))
            test.__name__ = "test_" + name
            setattr(test_class, test.__name__, test)
        return test_class

    return decorate
