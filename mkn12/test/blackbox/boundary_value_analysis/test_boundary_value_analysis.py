"""Black-box testing - Boundary Value Analysis (BVA).
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique: errors cluster at the edges of equivalence classes, so for every
boundary in the specification we test the value just below, on and just
above it (min-1, min, min+1, max-1, max, max+1).
Tool: Python unittest (run with coverage.py for coverage).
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
    file_with, json_file, new_applicant, registry_with_one, stored_record, temp_path)
from test_support.cases import cases


# US-01 boundaries: age 0 and 18, term 1 and 25, age + term = 75
@cases(validate_applicant_age, [
    ("age_minus_1", (-1, 10), ValueError),
    ("age_0", (0, 10), "UNDERAGE"),
    ("age_17", (17, 10), "UNDERAGE"),
    ("age_18", (18, 10), "VALID"),
    ("age_19", (19, 10), "VALID"),
    ("term_0", (30, 0), ValueError),
    ("term_1", (30, 1), "VALID"),
    ("term_2", (30, 2), "VALID"),
    ("term_24", (30, 24), "VALID"),
    ("term_25", (30, 25), "VALID"),
    ("term_26", (30, 26), ValueError),
    ("maturity_74", (64, 10), "VALID"),
    ("maturity_75", (65, 10), "VALID"),
    ("maturity_76", (66, 10), "TOO_OLD_AT_MATURITY"),
])
class TestValidateApplicantAge(unittest.TestCase):
    pass


# US-02 boundaries: compact length 5 and 7
@cases(normalise_uk_postcode, [
    ("length_4", ("A1AA",), ValueError),
    ("length_5", ("A11AA",), "A1 1AA"),
    ("length_6", ("LE17RH",), "LE1 7RH"),
    ("length_7", ("SW1A1AA",), "SW1A 1AA"),
    ("length_8", ("SW1AA1AA",), ValueError),
])
class TestNormaliseUkPostcode(unittest.TestCase):
    pass


# US-03 boundaries: total length 254, local part length 0/1, shortest domain
@cases(validate_email, [
    ("length_253", ("a" * 241 + "@example.com",), True),
    ("length_254", ("a" * 242 + "@example.com",), True),
    ("length_255", ("a" * 243 + "@example.com",), False),
    ("local_length_0", ("@example.com",), False),
    ("local_length_1", ("a@example.com",), True),
    ("shortest_valid", ("a@b.c",), True),
    ("one_char", ("a",), False),
])
class TestValidateEmail(unittest.TestCase):
    pass


# US-04 boundaries: sequence 1 and 9999, surname length 3, first name length 2
@cases(generate_applicant_id, [
    ("sequence_0", ("Meet", "Nayak", 0), ValueError),
    ("sequence_1", ("Meet", "Nayak", 1), "NAYME-0001"),
    ("sequence_2", ("Meet", "Nayak", 2), "NAYME-0002"),
    ("sequence_9998", ("Meet", "Nayak", 9998), "NAYME-9998"),
    ("sequence_9999", ("Meet", "Nayak", 9999), "NAYME-9999"),
    ("sequence_10000", ("Meet", "Nayak", 10000), ValueError),
    ("surname_length_1", ("Meet", "O", 5), "OXXME-0005"),
    ("surname_length_2", ("Meet", "Li", 5), "LIXME-0005"),
    ("surname_length_3", ("Meet", "Lee", 5), "LEEME-0005"),
    ("surname_length_4", ("Meet", "Long", 5), "LONME-0005"),
    ("first_name_length_1", ("A", "Nayak", 5), "NAYA-0005"),
])
class TestGenerateApplicantId(unittest.TestCase):
    pass


# US-05 boundaries: years 0, 1, 2 and 5
@cases(score_residential_stability, [
    ("years_minus_1", ("RENTING", -1), ValueError),
    ("years_0", ("RENTING", 0), 20),
    ("years_0_99", ("RENTING", 0.99), 20),
    ("years_1", ("RENTING", 1), 30),
    ("years_1_99", ("RENTING", 1.99), 30),
    ("years_2", ("RENTING", 2), 50),
    ("years_4_99", ("RENTING", 4.99), 50),
    ("years_5", ("RENTING", 5), 70),
    ("years_6", ("RENTING", 6), 70),
])
class TestScoreResidentialStability(unittest.TestCase):
    pass


# US-06 boundaries: age 17/18, maturity 75/76, registry size 0/1
@cases(register_applicant, [
    ("age_17", lambda: ({}, new_applicant(age=17, loan_term_years=1)), ValueError),
    ("age_18", lambda: ({}, new_applicant(age=18, loan_term_years=1)), "NAYME-0001"),
    ("maturity_75", lambda: ({}, new_applicant(age=70, loan_term_years=5)), "NAYME-0001"),
    ("maturity_76", lambda: ({}, new_applicant(age=71, loan_term_years=5)), ValueError),
    ("registry_size_0", lambda: ({}, new_applicant()), "NAYME-0001"),
    ("registry_size_1",
     lambda: (registry_with_one(), new_applicant(email="b@example.com")), "NAYME-0002"),
    ("email_differs_by_one_char",
     lambda: (registry_with_one(), new_applicant(email="meet@example.co")), "NAYME-0002"),
    ("email_same_except_case",
     lambda: (registry_with_one(), new_applicant(email="MEET@example.com")), ValueError),
])
class TestRegisterApplicant(unittest.TestCase):
    pass


def _registry_of(size):
    return {"ID-{:04d}".format(n): {"applicant_id": "ID-{:04d}".format(n)} for n in range(size)}


# US-07 boundaries: registry size 0/1/2, extension edge ".jso"
@cases(save_applicants, [
    ("size_0", lambda: ({}, temp_path("a.json")), 0),
    ("size_1", lambda: (_registry_of(1), temp_path("a.json")), 1),
    ("size_2", lambda: (_registry_of(2), temp_path("a.json")), 2),
    ("extension_one_char_short", lambda: (_registry_of(1), temp_path("a.jso")), ValueError),
])
class TestSaveApplicants(unittest.TestCase):
    pass


# US-08 boundaries: empty / whitespace / empty list / 1 and 2 records
@cases(load_applicants, [
    ("empty_file", lambda: (file_with(""),), {}),
    ("single_space", lambda: (file_with(" "),), {}),
    ("empty_list", lambda: (file_with("[]"),), {}),
    ("one_record", lambda: (json_file([{"applicant_id": "A"}]),), {"A": {"applicant_id": "A"}}),
    ("two_records", lambda: (json_file([{"applicant_id": "A"}, {"applicant_id": "B"}]),),
     {"A": {"applicant_id": "A"}, "B": {"applicant_id": "B"}}),
])
class TestLoadApplicants(unittest.TestCase):
    pass


# US-09 boundaries: years_at_address -1 / 0 / 1
@cases(update_applicant_details, [
    ("years_minus_1", lambda: (registry_with_one(), "NAYME-0001", "years_at_address", -1),
     ValueError),
    ("years_0", lambda: (registry_with_one(), "NAYME-0001", "years_at_address", 0),
     stored_record(years_at_address=0)),
    ("years_1", lambda: (registry_with_one(), "NAYME-0001", "years_at_address", 1),
     stored_record(years_at_address=1)),
])
class TestUpdateApplicantDetails(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
