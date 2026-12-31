"""White-box testing - Branch Testing (branch / decision coverage, Lab 10).
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique: every decision (if/elif/loop condition) must evaluate to both
True and False at least once. Decisions are named D1, D2, ... in the order
they appear in each function, and each case lists the outcomes it covers
(e.g. D1F D2T). Measured with coverage.py --branch (see run_tests.py).
"""

import unittest

from credit_scoring.applicant import ApplicantManager
generate_applicant_id = ApplicantManager.generate_applicant_id
load_applicants = ApplicantManager.load_applicants
normalise_uk_postcode = ApplicantManager.normalise_uk_postcode
register_applicant = ApplicantManager.register_applicant
save_applicants = ApplicantManager.save_applicants
score_residential_stability = ApplicantManager.score_residential_stability
update_applicant_details = ApplicantManager.update_applicant_details
validate_applicant_age = ApplicantManager.validate_applicant_age
validate_email = ApplicantManager.validate_email
from mkn12.test.fixtures import (
    file_with, json_file, missing_folder_path, new_applicant, registry_with_one,
    stored_record, temp_path)
from test_support.cases import cases


# US-01: D1 invalid input | D2 age < 18 | D3 age + term > 75
@cases(validate_applicant_age, [
    ("d1T", (30, 26), ValueError),
    ("d1F_d2T", (5, 10), "UNDERAGE"),
    ("d1F_d2F_d3T", (60, 20), "TOO_OLD_AT_MATURITY"),
    ("d1F_d2F_d3F", (20, 20), "VALID"),
])
class TestValidateApplicantAge(unittest.TestCase):
    pass


# US-02: D1 None | D2 length | D3 outward | D4 inward
@cases(normalise_uk_postcode, [
    ("d1T", (None,), ValueError),
    ("d1F_d2T", ("ABCDEFGHI",), ValueError),
    ("d1F_d2F_d3T", ("9A1 1AA",), ValueError),
    ("d1F_d2F_d3F_d4T", ("A1 AAA",), ValueError),
    ("d1F_d2F_d3F_d4F", ("a1 1aa",), "A1 1AA"),
])
class TestNormaliseUkPostcode(unittest.TestCase):
    pass


# US-03: D1 basic | D2 "@" count | D3 local/domain | D4 dot position
@cases(validate_email, [
    ("d1T", ("a b@c.com",), False),
    ("d1F_d2T", ("a@b@c.com",), False),
    ("d1F_d2F_d3T", ("a@bcom",), False),
    ("d1F_d2F_d3F_d4T", ("a@bc.com.",), False),
    ("d1F_d2F_d3F_d4F", ("a@bc.com",), True),
])
class TestValidateEmail(unittest.TestCase):
    pass


# US-04: D1 names missing | D2 sequence | D3 surname shorter than 3
@cases(generate_applicant_id, [
    ("d1T", ("Meet", "", 3), ValueError),
    ("d1F_d2T", ("Meet", "Nayak", 10000), ValueError),
    ("d1F_d2F_d3T", ("Meet", "Ng", 3), "NGXME-0003"),
    ("d1F_d2F_d3F", ("Meet", "Nayak", 3), "NAYME-0003"),
])
class TestGenerateApplicantId(unittest.TestCase):
    pass


# US-05: D1 years < 0 | D2 unknown status | D3 >= 5 | D4 >= 2 | D5 < 1
@cases(score_residential_stability, [
    ("d1T", ("MORTGAGE", -2), ValueError),
    ("d1F_d2T", ("CASTLE", 2), ValueError),
    ("d2F_d3T", ("MORTGAGE", 7), 90),
    ("d3F_d4T", ("MORTGAGE", 4), 70),
    ("d4F_d5T", ("MORTGAGE", 0.5), 40),
    ("d4F_d5F", ("MORTGAGE", 1.5), 50),
])
class TestScoreResidentialStability(unittest.TestCase):
    pass


# US-06: D0 field in applicant (comprehension) | D1 missing | D2 bad e-mail
#        D3 loop has another record | D4 duplicate | D5 age not VALID
@cases(register_applicant, [
    ("d0F_d1T", lambda: ({}, {"email": "a@b.com"}), ValueError),
    ("d0T_d1F_d2T", lambda: ({}, new_applicant(email="ab")), ValueError),
    ("d3T_d4T", lambda: (registry_with_one(), new_applicant()), ValueError),
    ("d3T_d4F_d3F_d5T",
     lambda: (registry_with_one(), new_applicant(email="z@z.com", age=80)), ValueError),
    ("d3F_d5F", lambda: ({}, new_applicant()), "NAYME-0001"),
])
class TestRegisterApplicant(unittest.TestCase):
    pass


# US-07: D1 empty path | D2 bad extension | D3 folder missing
@cases(save_applicants, [
    ("d1T", lambda: ({}, None), ValueError),
    ("d1F_d2T", lambda: ({}, temp_path("a.pdf")), ValueError),
    ("d2F_d3T", lambda: ({}, missing_folder_path()), ValueError),
    ("d2F_d3F", lambda: (registry_with_one(), temp_path("a.txt")), 1),
])
class TestSaveApplicants(unittest.TestCase):
    pass


# US-08: D1 file missing | D2 blank | D3 JSON error (except) | D4 not a list
#        D5 loop has a record | D6 record without id
@cases(load_applicants, [
    ("d1T", lambda: (temp_path("x.json"),), {}),
    ("d1F_d2T", lambda: (file_with(""),), {}),
    ("d2F_d3T", lambda: (file_with("[1,"),), ValueError),
    ("d3F_d4T", lambda: (file_with('"text"'),), ValueError),
    ("d4F_d5T_d6T", lambda: (json_file([{"name": "x"}]),), ValueError),
    ("d4F_d5T_d6F_d5F", lambda: (json_file([stored_record()]),), registry_with_one()),
])
class TestLoadApplicants(unittest.TestCase):
    pass


# US-09: D1 unknown id | D2 bad field | D3 email | D3a invalid | D4 postcode
#        D5 status | D5a unknown | D6 years < 0
@cases(update_applicant_details, [
    ("d1T", lambda: ({}, "NAYME-0001", "email", "a@b.com"), ValueError),
    ("d1F_d2T", lambda: (registry_with_one(), "NAYME-0001", "last_name", "X"), ValueError),
    ("d3T_d3aT", lambda: (registry_with_one(), "NAYME-0001", "email", "no"), ValueError),
    ("d3T_d3aF", lambda: (registry_with_one(), "NAYME-0001", "email", "ok@ok.com"),
     stored_record(email="ok@ok.com")),
    ("d3F_d4T", lambda: (registry_with_one(), "NAYME-0001", "postcode", "sw1a1aa"),
     stored_record(postcode="SW1A 1AA")),
    ("d4F_d5T_d5aT", lambda: (registry_with_one(), "NAYME-0001", "residential_status", "igloo"),
     ValueError),
    ("d4F_d5T_d5aF", lambda: (registry_with_one(), "NAYME-0001", "residential_status", "renting"),
     stored_record(residential_status="RENTING")),
    ("d5F_d6T", lambda: (registry_with_one(), "NAYME-0001", "years_at_address", -3), ValueError),
    ("d5F_d6F", lambda: (registry_with_one(), "NAYME-0001", "years_at_address", 3),
     stored_record(years_at_address=3)),
])
class TestUpdateApplicantDetails(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
