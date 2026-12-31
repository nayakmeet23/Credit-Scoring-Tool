"""Black-box testing - Equivalence Partitioning (EP).
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique: the input domain of each function is split into equivalence
classes (ECs) that the specification treats the same way. One
representative value is tested per class, for valid (V) and invalid (I)
classes. Tool: Python unittest (run with coverage.py for coverage).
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


# US-01 validate_applicant_age(age, loan_term_years)
# age:  EC1 age < 0 (I) | EC2 0 <= age < 18 (V) | EC3 age >= 18 (V)
# term: EC4 term < 1 (I) | EC5 1 <= term <= 25 (V) | EC6 term > 25 (I)
# maturity: EC7 age + term <= 75 (V) | EC8 age + term > 75 (V)
@cases(validate_applicant_age, [
    ("ec3_ec5_ec7_adult_valid", (30, 10), "VALID"),
    ("ec2_minor", (10, 5), "UNDERAGE"),
    ("ec8_too_old_at_maturity", (70, 10), "TOO_OLD_AT_MATURITY"),
    ("ec1_negative_age", (-5, 10), ValueError),
    ("ec4_term_below_range", (30, 0), ValueError),
    ("ec6_term_above_range", (30, 30), ValueError),
])
class TestValidateApplicantAge(unittest.TestCase):
    pass


# US-02 normalise_uk_postcode(postcode)
# EC1 valid with space | EC2 valid, no space, lower case | EC3 None
# EC4 under 5 chars | EC5 over 7 chars | EC6 outward starts with a digit
# EC7 outward has a symbol | EC8 inward does not start with a digit
# EC9 inward letters are not letters
@cases(normalise_uk_postcode, [
    ("ec1_valid_with_space", ("LE1 7RH",), "LE1 7RH"),
    ("ec2_valid_lower_no_space", ("sw1a1aa",), "SW1A 1AA"),
    ("ec3_none", (None,), ValueError),
    ("ec4_too_short", ("LE1",), ValueError),
    ("ec5_too_long", ("LE11 7RHX",), ValueError),
    ("ec6_outward_starts_with_digit", ("1E1 7RH",), ValueError),
    ("ec7_outward_has_symbol", ("L-1 7RH",), ValueError),
    ("ec8_inward_starts_with_letter", ("LE1 ARH",), ValueError),
    ("ec9_inward_ends_with_digit", ("LE1 77H",), ValueError),
])
class TestNormaliseUkPostcode(unittest.TestCase):
    pass


# US-03 validate_email(email)
# EC1 valid | EC2 empty | EC3 contains space | EC4 longer than 254
# EC5 no "@" | EC6 two "@" | EC7 empty local part | EC8 domain without dot
# EC9 domain starts with dot | EC10 domain ends with dot
@cases(validate_email, [
    ("ec1_valid", ("meet@example.com",), True),
    ("ec2_empty", ("",), False),
    ("ec3_contains_space", ("meet nayak@example.com",), False),
    ("ec4_too_long", ("a" * 250 + "@example.com",), False),
    ("ec5_no_at", ("meet.example.com",), False),
    ("ec6_two_at", ("meet@@example.com",), False),
    ("ec7_empty_local", ("@example.com",), False),
    ("ec8_domain_without_dot", ("meet@example",), False),
    ("ec9_domain_starts_with_dot", ("meet@.example.com",), False),
    ("ec10_domain_ends_with_dot", ("meet@example.com.",), False),
])
class TestValidateEmail(unittest.TestCase):
    pass


# US-04 generate_applicant_id(first_name, last_name, sequence)
# EC1 normal names, sequence 1-9999 | EC2 surname under 3 letters (padded)
# EC3 missing first name | EC4 missing last name | EC5 sequence < 1
# EC6 sequence > 9999
@cases(generate_applicant_id, [
    ("ec1_normal", ("Meet", "Nayak", 1), "NAYME-0001"),
    ("ec2_short_surname_padded", ("Jo", "Li", 12), "LIXJO-0012"),
    ("ec3_missing_first_name", ("", "Nayak", 1), ValueError),
    ("ec4_missing_last_name", ("Meet", "", 1), ValueError),
    ("ec5_sequence_below_range", ("Meet", "Nayak", 0), ValueError),
    ("ec6_sequence_above_range", ("Meet", "Nayak", 10000), ValueError),
])
class TestGenerateApplicantId(unittest.TestCase):
    pass


# US-05 score_residential_stability(status, years_at_address)
# status: EC1 HOMEOWNER | EC2 MORTGAGE | EC3 RENTING | EC4 WITH_PARENTS
#         EC5 lower-case valid | EC6 unknown (I)
# years:  EC7 >= 5 | EC8 2-5 | EC9 1-2 | EC10 0-1 | EC11 negative (I)
@cases(score_residential_stability, [
    ("ec1_ec7_homeowner_long", ("HOMEOWNER", 6), 100),
    ("ec2_ec9_mortgage_medium_short", ("MORTGAGE", 1.5), 50),
    ("ec3_ec8_renting_medium", ("RENTING", 3), 50),
    ("ec4_ec10_with_parents_new", ("WITH_PARENTS", 0), 10),
    ("ec5_lower_case_status", ("renting", 1), 30),
    ("ec6_unknown_status", ("CARAVAN", 2), ValueError),
    ("ec11_negative_years", ("RENTING", -1), ValueError),
])
class TestScoreResidentialStability(unittest.TestCase):
    pass


# US-06 register_applicant(registry, applicant)
# EC1 valid new applicant | EC2 missing field | EC3 invalid e-mail
# EC4 duplicate e-mail | EC5 underage | EC6 too old at maturity
@cases(register_applicant, [
    ("ec1_valid_first_applicant", lambda: ({}, new_applicant()), "NAYME-0001"),
    ("ec1_valid_second_applicant",
     lambda: (registry_with_one(), new_applicant(email="other@example.com")), "NAYME-0002"),
    ("ec2_missing_field", lambda: ({}, {"first_name": "Meet"}), ValueError),
    ("ec3_invalid_email", lambda: ({}, new_applicant(email="not-an-email")), ValueError),
    ("ec4_duplicate_email", lambda: (registry_with_one(), new_applicant()), ValueError),
    ("ec5_underage", lambda: ({}, new_applicant(age=16)), ValueError),
    ("ec6_too_old_at_maturity", lambda: ({}, new_applicant(age=72, loan_term_years=5)), ValueError),
])
class TestRegisterApplicant(unittest.TestCase):
    pass


# US-07 save_applicants(registry, file_path)
# EC1 valid .json path | EC2 valid .txt path | EC3 empty path
# EC4 other extension | EC5 folder does not exist
@cases(save_applicants, [
    ("ec1_valid_json", lambda: (registry_with_one(), temp_path("a.json")), 1),
    ("ec2_valid_txt", lambda: (registry_with_one(), temp_path("a.txt")), 1),
    ("ec3_empty_path", lambda: (registry_with_one(), ""), ValueError),
    ("ec4_wrong_extension", lambda: (registry_with_one(), temp_path("a.csv")), ValueError),
    ("ec5_missing_folder", lambda: (registry_with_one(), missing_folder_path()), ValueError),
])
class TestSaveApplicants(unittest.TestCase):
    pass


# US-08 load_applicants(file_path)
# EC1 missing file | EC2 empty file | EC3 valid list | EC4 corrupted JSON
# EC5 JSON that is not a list | EC6 record without applicant_id
@cases(load_applicants, [
    ("ec1_missing_file", lambda: (temp_path("none.json"),), {}),
    ("ec2_empty_file", lambda: (file_with(""),), {}),
    ("ec3_valid_list", lambda: (json_file([stored_record()]),), registry_with_one()),
    ("ec4_corrupted", lambda: (file_with("[{broken"),), ValueError),
    ("ec5_not_a_list", lambda: (file_with('{"a": 1}'),), ValueError),
    ("ec6_record_without_id", lambda: (json_file([{"first_name": "Meet"}]),), ValueError),
])
class TestLoadApplicants(unittest.TestCase):
    pass


# US-09 update_applicant_details(registry, applicant_id, field, value)
# EC1 valid e-mail | EC2 invalid e-mail | EC3 postcode | EC4 valid status
# EC5 unknown status | EC6 valid years | EC7 negative years
# EC8 unknown applicant | EC9 field that cannot be updated
@cases(update_applicant_details, [
    ("ec1_valid_email", lambda: (registry_with_one(), "NAYME-0001", "email", "new@example.com"),
     stored_record(email="new@example.com")),
    ("ec2_invalid_email", lambda: (registry_with_one(), "NAYME-0001", "email", "bad"), ValueError),
    ("ec3_postcode_normalised", lambda: (registry_with_one(), "NAYME-0001", "postcode", "le1 7rh"),
     stored_record(postcode="LE1 7RH")),
    ("ec4_valid_status", lambda: (registry_with_one(), "NAYME-0001", "residential_status", "homeowner"),
     stored_record(residential_status="HOMEOWNER")),
    ("ec5_unknown_status", lambda: (registry_with_one(), "NAYME-0001", "residential_status", "boat"),
     ValueError),
    ("ec6_valid_years", lambda: (registry_with_one(), "NAYME-0001", "years_at_address", 4),
     stored_record(years_at_address=4)),
    ("ec7_negative_years", lambda: (registry_with_one(), "NAYME-0001", "years_at_address", -2),
     ValueError),
    ("ec8_unknown_applicant", lambda: (registry_with_one(), "XXXXX-9999", "email", "a@b.com"),
     ValueError),
    ("ec9_field_not_updatable", lambda: (registry_with_one(), "NAYME-0001", "age", 30), ValueError),
])
class TestUpdateApplicantDetails(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
