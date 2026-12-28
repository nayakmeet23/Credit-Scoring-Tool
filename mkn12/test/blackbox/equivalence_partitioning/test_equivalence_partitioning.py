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


if __name__ == "__main__":
    unittest.main()
