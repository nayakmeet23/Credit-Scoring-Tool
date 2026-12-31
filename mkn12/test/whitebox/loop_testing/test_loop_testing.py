"""White-box testing - Loop Testing.
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique (Lab 9, simple loops): each loop is run with 0 passes (skipped),
1 pass, 2 passes, a typical number of passes and a large number of passes,
plus exits from inside the loop. test_support.loops counts the passes the
loop really made, so every test checks both the number of passes and the
result. Neither loop has a fixed maximum, so the "n - 1, n, n + 1" cases
become a large registry/file (100 records).

Loops in this module:
  US-06 register_applicant: for existing in registry.values() - duplicate e-mail check
  US-08 load_applicants:    for record in records            - build the registry
Tool: unittest + coverage.py --branch.
"""

import json
import unittest

from credit_scoring.applicant import ApplicantManager
load_applicants = ApplicantManager.load_applicants
register_applicant = ApplicantManager.register_applicant
from mkn12.test.fixtures import file_with, new_applicant, stored_record, temp_path
from test_support.loops import loop_cases


def registry_of(count):
    """A registry holding `count` stored applicants with different e-mails."""
    registry = {}
    for number in range(1, count + 1):
        record = stored_record(email="person{}@example.com".format(number),
                               applicant_id="NAYME-{:04d}".format(number))
        registry[record["applicant_id"]] = record
    return registry


def registry_with_duplicate_at(position, count):
    """A registry of `count` applicants where record number `position` uses meet@example.com."""
    registry = registry_of(count)
    key = "NAYME-{:04d}".format(position)
    registry[key]["email"] = "MEET@example.com"
    return registry


def without_age():
    """A new applicant with the required field "age" missing."""
    applicant = new_applicant()
    del applicant["age"]
    return applicant


def records_file(count, bad_at=None):
    """A JSON file with `count` records; record number bad_at has no applicant_id."""
    records = [stored_record(applicant_id="NAYME-{:04d}".format(n)) for n in range(1, count + 1)]
    if bad_at:
        del records[bad_at - 1]["applicant_id"]
    return file_with(json.dumps(records))


# US-06 register_applicant - loop over the existing applicants
@loop_cases(register_applicant, [
    ("skip_loop_empty_registry", lambda: ({}, new_applicant()), 0, "NAYME-0001"),
    ("one_pass", lambda: (registry_of(1), new_applicant()), 1, "NAYME-0002"),
    ("two_passes", lambda: (registry_of(2), new_applicant()), 2, "NAYME-0003"),
    ("typical_10_passes", lambda: (registry_of(10), new_applicant()), 10, "NAYME-0011"),
    ("large_100_passes", lambda: (registry_of(100), new_applicant()), 100, "NAYME-0101"),
    ("exit_in_first_pass", lambda: (registry_with_duplicate_at(1, 5), new_applicant()), 1, ValueError),
    ("exit_in_third_pass", lambda: (registry_with_duplicate_at(3, 5), new_applicant()), 3, ValueError),
    ("exit_in_last_pass", lambda: (registry_with_duplicate_at(5, 5), new_applicant()), 5, ValueError),
    ("not_reached_invalid_email", lambda: (registry_of(3), new_applicant(email="bad")), 0, ValueError),
    ("not_reached_missing_field", lambda: (registry_of(3), without_age()), 0, ValueError),
    ("all_passes_then_underage", lambda: (registry_of(3), new_applicant(age=17)), 3, ValueError),
])
class TestRegisterApplicantLoop(unittest.TestCase):
    pass


# US-08 load_applicants - loop over the records read from the file
@loop_cases(load_applicants, [
    ("skip_loop_empty_list", lambda: (file_with("[]"),), 0, {}),
    ("one_pass", lambda: (records_file(1),), 1,
     {"NAYME-0001": stored_record(applicant_id="NAYME-0001")}),
    ("two_passes", lambda: (records_file(2),), 2,
     {"NAYME-{:04d}".format(n): stored_record(applicant_id="NAYME-{:04d}".format(n)) for n in (1, 2)}),
    ("typical_10_passes", lambda: (records_file(10),), 10,
     {"NAYME-{:04d}".format(n): stored_record(applicant_id="NAYME-{:04d}".format(n)) for n in range(1, 11)}),
    ("large_100_passes", lambda: (records_file(100),), 100,
     {"NAYME-{:04d}".format(n): stored_record(applicant_id="NAYME-{:04d}".format(n)) for n in range(1, 101)}),
    ("exit_in_first_pass", lambda: (records_file(4, bad_at=1),), 1, ValueError),
    ("exit_in_third_pass", lambda: (records_file(4, bad_at=3),), 3, ValueError),
    ("not_reached_not_a_list", lambda: (file_with("{}"),), 0, ValueError),
    ("not_reached_missing_file", lambda: (temp_path("absent.json"),), 0, {}),
    ("not_reached_blank_file", lambda: (file_with("  "),), 0, {}),
    ("not_reached_corrupted_file", lambda: (file_with("[{"),), 0, ValueError),
])
class TestLoadApplicantsLoop(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
