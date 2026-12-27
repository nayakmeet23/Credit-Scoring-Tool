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


if __name__ == "__main__":
    unittest.main()
