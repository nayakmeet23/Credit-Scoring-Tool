"""White-box testing - Statement Testing (statement coverage, Lab 10).
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique: choose the smallest set of inputs that executes every statement
of each function at least once (100% statement coverage). The statements
each case reaches are listed next to it. Measured with coverage.py
(see run_tests.py).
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


# US-01: S1 raise | S2 return UNDERAGE | S3 return TOO_OLD | S4 return VALID
@cases(validate_applicant_age, [
    ("s1_raise", (-1, 5), ValueError),
    ("s2_underage", (17, 5), "UNDERAGE"),
    ("s3_too_old", (71, 5), "TOO_OLD_AT_MATURITY"),
    ("s4_valid", (30, 5), "VALID"),
])
class TestValidateApplicantAge(unittest.TestCase):
    pass


# US-02: S1 raise None | S2 raise length | S3 raise outward | S4 raise inward | S5 return
@cases(normalise_uk_postcode, [
    ("s1_none", (None,), ValueError),
    ("s2_length", ("AB1",), ValueError),
    ("s3_outward", ("1B1 7RH",), ValueError),
    ("s4_inward", ("LE1 7R1",), ValueError),
    ("s5_valid", ("le1 7rh",), "LE1 7RH"),
])
class TestNormaliseUkPostcode(unittest.TestCase):
    pass


# US-03: S1 False (basic) | S2 False (@ count) | S3 split + False (local/domain)
#        S4 False (dots) | S5 True
@cases(validate_email, [
    ("s1_basic_check", ("",), False),
    ("s2_at_count", ("ab.com",), False),
    ("s3_split_local_domain", ("ab@com",), False),
    ("s4_leading_dot", ("ab@.com",), False),
    ("s5_valid", ("ab@c.com",), True),
])
class TestValidateEmail(unittest.TestCase):
    pass


# US-04: S1 raise names | S2 raise sequence | S3 build parts + pad + return
@cases(generate_applicant_id, [
    ("s1_missing_name", ("", "Li", 1), ValueError),
    ("s2_bad_sequence", ("Jo", "Li", 0), ValueError),
    ("s3_padding_and_return", ("Jo", "Li", 1), "LIXJO-0001"),
])
class TestGenerateApplicantId(unittest.TestCase):
    pass


# US-05: S1 raise years | S2 raise status | S3 +40 | S4 +20 | S5 -10 | S6 return
@cases(score_residential_stability, [
    ("s1_negative_years", ("RENTING", -1), ValueError),
    ("s2_unknown_status", ("BOAT", 1), ValueError),
    ("s3_plus_40", ("RENTING", 5), 70),
    ("s4_plus_20", ("RENTING", 2), 50),
    ("s5_minus_10_and_return", ("RENTING", 0), 20),
])
class TestScoreResidentialStability(unittest.TestCase):
    pass


# US-06: S1 raise missing | S2 raise e-mail | S3 loop body + raise duplicate
#        S4 raise age | S5 build record + store + return
@cases(register_applicant, [
    ("s1_missing", lambda: ({}, {}), ValueError),
    ("s2_bad_email", lambda: ({}, new_applicant(email="x")), ValueError),
    ("s3_duplicate", lambda: (registry_with_one(), new_applicant()), ValueError),
    ("s4_age", lambda: ({}, new_applicant(age=12)), ValueError),
    ("s5_success", lambda: (registry_with_one(), new_applicant(email="n@example.com")), "NAYME-0002"),
])
class TestRegisterApplicant(unittest.TestCase):
    pass


# US-07: S1 raise empty | S2 raise extension | S3 raise folder | S4 sort + write + return
@cases(save_applicants, [
    ("s1_empty_path", lambda: ({}, ""), ValueError),
    ("s2_extension", lambda: ({}, temp_path("a.doc")), ValueError),
    ("s3_missing_folder", lambda: ({}, missing_folder_path()), ValueError),
    ("s4_write", lambda: (registry_with_one(), temp_path("a.json")), 1),
])
class TestSaveApplicants(unittest.TestCase):
    pass


# US-08: S1 return {} missing | S2 return {} blank | S3 raise corrupted
#        S4 raise not list | S5 raise no id | S6 loop store + return
@cases(load_applicants, [
    ("s1_missing", lambda: (temp_path("no.json"),), {}),
    ("s2_blank", lambda: (file_with("  "),), {}),
    ("s3_corrupted", lambda: (file_with("{oops"),), ValueError),
    ("s4_not_list", lambda: (file_with("42"),), ValueError),
    ("s5_no_id", lambda: (json_file([{}]),), ValueError),
    ("s6_success", lambda: (json_file([stored_record()]),), registry_with_one()),
])
class TestLoadApplicants(unittest.TestCase):
    pass


# US-09: S1 raise unknown id | S2 raise field | S3 raise e-mail | S4 normalise postcode
#        S5 raise status | S6 upper status | S7 raise years | S8 store + return
@cases(update_applicant_details, [
    ("s1_unknown_id", lambda: ({}, "X", "email", "a@b.com"), ValueError),
    ("s2_bad_field", lambda: (registry_with_one(), "NAYME-0001", "age", 1), ValueError),
    ("s3_bad_email", lambda: (registry_with_one(), "NAYME-0001", "email", "x"), ValueError),
    ("s4_postcode", lambda: (registry_with_one(), "NAYME-0001", "postcode", "le1 7rh"),
     stored_record(postcode="LE1 7RH")),
    ("s5_bad_status", lambda: (registry_with_one(), "NAYME-0001", "residential_status", "x"),
     ValueError),
    ("s6_status", lambda: (registry_with_one(), "NAYME-0001", "residential_status", "mortgage"),
     stored_record(residential_status="MORTGAGE")),
    ("s7_negative_years", lambda: (registry_with_one(), "NAYME-0001", "years_at_address", -1),
     ValueError),
])
class TestUpdateApplicantDetails(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
