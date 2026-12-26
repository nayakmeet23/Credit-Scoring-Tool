"""Support code for category partition testing with TSLgenerator (Lab 8).

For every function there is a TSL specification (categories, choices and
constraints such as [error], [single], [property X] and [if X]) in
<member>/test/blackbox/category_partition/tsl/<story>_<function>.txt.
TSLgenerator turns it into test frames, saved next to it as .tsl:

    TSLgenerator-linux -s US-01_validate_applicant_age.txt
    TSLgenerator-linux US-01_validate_applicant_age.txt -o US-01_validate_applicant_age.tsl

tsl_frames() reads the saved frames, and each test case gives the concrete
input chosen for one frame. A final test checks that every frame in the
.tsl file has exactly one test case, so the code and the specification
cannot drift apart.
"""

import os
import re

FRAME = re.compile(r"^Test Case (\d+)\s+(?:<(single|error)>|\(Key = ([\d.]+)\))")


def parse_frames(path):
    """Return {frame number: (kind, key, {category: choice})} from a .tsl file."""
    frames = {}
    current = None
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            match = FRAME.match(line.strip())
            if match:
                number = int(match.group(1))
                kind = match.group(2) or "normal"
                current = {}
                frames[number] = (kind, match.group(3) or "", current)
            elif current is not None and ":" in line and line.startswith("   "):
                category, choice = line.split(":", 1)
                current[category.strip()] = choice.strip()
    return frames


def tsl_frames(function, tsl_path, rows):
    """Class decorator: one test per (frame number, arguments, expected) row.

    arguments may be a tuple or a callable returning a fresh tuple.
    """
    frames = parse_frames(tsl_path)

    def decorate(test_class):
        for number, arguments, expected in rows:
            kind, key, choices = frames[number]

            def test(self, arguments=arguments, expected=expected):
                args = arguments() if callable(arguments) else arguments
                if isinstance(expected, type) and issubclass(expected, BaseException):
                    with self.assertRaises(expected):
                        function(*args)
                elif isinstance(expected, float):
                    self.assertAlmostEqual(function(*args), expected, places=2)
                else:
                    self.assertEqual(function(*args), expected)

            test.__name__ = "test_frame_{:02d}_{}".format(number, function.__name__)
            test.__doc__ = "Frame {} <{}{}>: {}".format(
                number, kind, " " + key if key else "",
                "; ".join("{} = {}".format(c, v) for c, v in choices.items()))
            setattr(test_class, test.__name__, test)

        def test_every_frame_has_a_test(self):
            self.assertEqual(sorted(r[0] for r in rows), sorted(frames),
                             "{} must have exactly one test per frame".format(os.path.basename(tsl_path)))

        test_every_frame_has_a_test.__name__ = "test_{}_all_frames_covered".format(function.__name__)
        setattr(test_class, test_every_frame_has_a_test.__name__, test_every_frame_has_a_test)
        return test_class

    return decorate
