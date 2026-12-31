"""Black-box testing - Category Partition (TSLgenerator).
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique (Lab 8, Ostrand & Balcer): for each function the parameters and
environment are split into categories, each category into choices, and
constraints are added ([error] and [single] give one frame, [property X] /
[if X] remove combinations that cannot happen). The specification for each
user story is in tsl/<story>_<function>.txt and the frames TSLgenerator
produced from it are in tsl/<story>_<function>.tsl:

    TSLgenerator-linux tsl/US-xx_<function>.txt -o tsl/US-xx_<function>.tsl

Every frame becomes exactly one test case below (frame number, concrete
inputs chosen for its choices, expected result). The last test of each class
checks that no frame was skipped.
Tool: TSLgenerator + Python unittest (run with coverage.py).
"""

import os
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
    InTempFolder, file_with, json_file, missing_folder_path, new_applicant, registry_with_one,
    stored_record, temp_path)
from test_support.tsl import tsl_frames

TSL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tsl")


def without(record, field):
    """A copy of record with one field removed."""
    record = dict(record)
    del record[field]
    return record


def registry_of(count):
    """A registry with `count` stored applicants (different e-mails and ids)."""
    registry = {}
    for number in range(1, count + 1):
        record = stored_record(email="person{}@example.com".format(number),
                               applicant_id="NAYME-{:04d}".format(number))
        registry[record["applicant_id"]] = record
    return registry


def records_of(count):
    """The records of registry_of(count), as stored in a file."""
    return list(registry_of(count).values())


# US-01 validate_applicant_age - 10 frames from tsl/US-01_validate_applicant_age.tsl
@tsl_frames(validate_applicant_age, os.path.join(TSL, "US-01_validate_applicant_age.tsl"), [
    (1, (-1, 10), ValueError),
    (2, (80, 10), 'TOO_OLD_AT_MATURITY'),
    (3, (30, 0), ValueError),
    (4, (30, 26), ValueError),
    (5, (17, 10), 'UNDERAGE'),
    (6, (17, 20), 'UNDERAGE'),
    (7, (30, 10), 'VALID'),
    (8, (30, 20), 'VALID'),
    (9, (60, 10), 'VALID'),
    (10, (60, 20), 'TOO_OLD_AT_MATURITY'),
])
class TestValidateApplicantAgeFrames(unittest.TestCase):
    pass


# US-02 normalise_uk_postcode - 17 frames from tsl/US-02_normalise_uk_postcode.tsl
@tsl_frames(normalise_uk_postcode, os.path.join(TSL, "US-02_normalise_uk_postcode.tsl"), [
    (1, ("",), ValueError),
    (2, ('  LE4   6PZ ',), 'LE4 6PZ'),
    (3, ('LE4 PZ6',), ValueError),
    (4, ('A1 1',), ValueError),
    (5, ('LE44 6PZZ',), ValueError),
    (6, ('m1 1ae',), 'M1 1AE'),
    (7, ('le4 6pz',), 'LE4 6PZ'),
    (8, ('sw1a 1aa',), 'SW1A 1AA'),
    (9, ('m11ae',), 'M1 1AE'),
    (10, ('le46pz',), 'LE4 6PZ'),
    (11, ('sw1a1aa',), 'SW1A 1AA'),
    (12, ('M1 1AE',), 'M1 1AE'),
    (13, ('LE4 6PZ',), 'LE4 6PZ'),
    (14, ('SW1A 1AA',), 'SW1A 1AA'),
    (15, ('M11AE',), 'M1 1AE'),
    (16, ('LE46PZ',), 'LE4 6PZ'),
    (17, ('SW1A1AA',), 'SW1A 1AA'),
])
class TestNormaliseUkPostcodeFrames(unittest.TestCase):
    pass


# US-03 validate_email - 15 frames from tsl/US-03_validate_email.tsl
@tsl_frames(validate_email, os.path.join(TSL, "US-03_validate_email.tsl"), [
    (1, ("",), False),
    (2, ('meetexample.com',), False),
    (3, ('meet@@example.com',), False),
    (4, ('@example.com',), False),
    (5, ('meet@example',), False),
    (6, ('meet@.example.com',), False),
    (7, ('meet@example.com.',), False),
    (8, ('meet nayak@example.com',), False),
    (9, ("m" * 250 + "@example.com",), False),
    (10, ('meet@example.com',), True),
    (11, ('meet@mail.le.ac.uk',), True),
    (12, ('meet.nayak@example.com',), True),
    (13, ('meet.nayak@mail.le.ac.uk',), True),
    (14, ('meet+loans@example.com',), True),
    (15, ('meet+loans@mail.le.ac.uk',), True),
])
class TestValidateEmailFrames(unittest.TestCase):
    pass


# US-04 generate_applicant_id - 12 frames from tsl/US-04_generate_applicant_id.tsl
@tsl_frames(generate_applicant_id, os.path.join(TSL, "US-04_generate_applicant_id.tsl"), [
    (1, ('', 'Nayak', 7), ValueError),
    (2, ('Meet', '', 7), ValueError),
    (3, ('Meet', 'Nayak', 0), ValueError),
    (4, ('Meet', 'Nayak', 10000), ValueError),
    (5, ('M', 'Li', 7), 'LIXM-0007'),
    (6, ('M', 'Li', 9999), 'LIXM-9999'),
    (7, ('M', 'Nayak', 7), 'NAYM-0007'),
    (8, ('M', 'Nayak', 9999), 'NAYM-9999'),
    (9, ('Meet', 'Li', 7), 'LIXME-0007'),
    (10, ('Meet', 'Li', 9999), 'LIXME-9999'),
    (11, ('Meet', 'Nayak', 7), 'NAYME-0007'),
    (12, ('Meet', 'Nayak', 9999), 'NAYME-9999'),
])
class TestGenerateApplicantIdFrames(unittest.TestCase):
    pass


# US-05 score_residential_stability - 12 frames from tsl/US-05_score_residential_stability.tsl
@tsl_frames(score_residential_stability, os.path.join(TSL, "US-05_score_residential_stability.tsl"), [
    (1, ('LODGER', 1), ValueError),
    (2, ('MORTGAGE', 1), 50),
    (3, ('WITH_PARENTS', 1), 20),
    (4, ('RENTING', -1), ValueError),
    (5, ('HOMEOWNER', 0.5), 50),
    (6, ('HOMEOWNER', 1), 60),
    (7, ('HOMEOWNER', 3), 80),
    (8, ('HOMEOWNER', 7), 100),
    (9, ('RENTING', 0.5), 20),
    (10, ('RENTING', 1), 30),
    (11, ('RENTING', 3), 50),
    (12, ('RENTING', 7), 70),
])
class TestScoreResidentialStabilityFrames(unittest.TestCase):
    pass


# US-06 register_applicant - 9 frames from tsl/US-06_register_applicant.tsl
@tsl_frames(register_applicant, os.path.join(TSL, "US-06_register_applicant.tsl"), [
    (1, lambda: (registry_with_one(email="MEET@example.com"), new_applicant()), ValueError),
    (2, lambda: ({}, without(new_applicant(), "age")), ValueError),
    (3, lambda: ({}, new_applicant(email="meet.example.com")), ValueError),
    (4, lambda: ({}, new_applicant(age=17)), ValueError),
    (5, lambda: ({}, new_applicant(age=72, loan_term_years=5)), ValueError),
    (6, lambda: ({}, new_applicant()), 'NAYME-0001'),
    (7, lambda: ({}, new_applicant(postcode="LE4 6PZ")), 'NAYME-0001'),
    (8, lambda: (registry_with_one(email="other@example.com"), new_applicant()), 'NAYME-0002'),
    (9, lambda: (registry_with_one(email="other@example.com"), new_applicant(postcode="LE4 6PZ")), 'NAYME-0002'),
])
class TestRegisterApplicantFrames(unittest.TestCase):
    pass


# US-07 save_applicants - 10 frames from tsl/US-07_save_applicants.tsl
@tsl_frames(save_applicants, os.path.join(TSL, "US-07_save_applicants.tsl"), [
    (1, lambda: (registry_with_one(), ""), ValueError),
    (2, lambda: (registry_with_one(), temp_path('applicants.csv')), ValueError),
    (3, lambda: (registry_with_one(), os.path.join(missing_folder_path(), 'applicants.json')), ValueError),
    (4, lambda: (registry_with_one(), 'applicants.json'), 1),
    (5, lambda: ({}, temp_path('applicants.json')), 0),
    (6, lambda: ({}, temp_path('applicants.txt')), 0),
    (7, lambda: (registry_with_one(), temp_path('applicants.json')), 1),
    (8, lambda: (registry_with_one(), temp_path('applicants.txt')), 1),
    (9, lambda: (registry_of(3), temp_path('applicants.json')), 3),
    (10, lambda: (registry_of(3), temp_path('applicants.txt')), 3),
])
class TestSaveApplicantsFrames(InTempFolder, unittest.TestCase):
    pass


# US-08 load_applicants - 8 frames from tsl/US-08_load_applicants.tsl
@tsl_frames(load_applicants, os.path.join(TSL, "US-08_load_applicants.tsl"), [
    (1, lambda: (temp_path("absent.json"),), {}),
    (2, lambda: (file_with("  \n"),), {}),
    (3, lambda: (file_with("[{"),), ValueError),
    (4, lambda: (file_with("{}"),), ValueError),
    (5, lambda: (json_file([{"first_name": "Meet"}]),), ValueError),
    (6, lambda: (json_file(records_of(0)),), {}),
    (7, lambda: (json_file(records_of(1)),), {'NAYME-0001': {'age': 24,
                     'applicant_id': 'NAYME-0001',
                     'email': 'person1@example.com',
                     'first_name': 'Meet',
                     'last_name': 'Nayak',
                     'loan_term_years': 5,
                     'postcode': 'LE4 6PZ',
                     'residential_status': 'RENTING',
                     'years_at_address': 2}}),
    (8, lambda: (json_file(records_of(3)),), {'NAYME-0001': {'age': 24,
                     'applicant_id': 'NAYME-0001',
                     'email': 'person1@example.com',
                     'first_name': 'Meet',
                     'last_name': 'Nayak',
                     'loan_term_years': 5,
                     'postcode': 'LE4 6PZ',
                     'residential_status': 'RENTING',
                     'years_at_address': 2},
      'NAYME-0002': {'age': 24,
                     'applicant_id': 'NAYME-0002',
                     'email': 'person2@example.com',
                     'first_name': 'Meet',
                     'last_name': 'Nayak',
                     'loan_term_years': 5,
                     'postcode': 'LE4 6PZ',
                     'residential_status': 'RENTING',
                     'years_at_address': 2},
      'NAYME-0003': {'age': 24,
                     'applicant_id': 'NAYME-0003',
                     'email': 'person3@example.com',
                     'first_name': 'Meet',
                     'last_name': 'Nayak',
                     'loan_term_years': 5,
                     'postcode': 'LE4 6PZ',
                     'residential_status': 'RENTING',
                     'years_at_address': 2}}),
])
class TestLoadApplicantsFrames(unittest.TestCase):
    pass


# US-09 update_applicant_details - 8 frames from tsl/US-09_update_applicant_details.tsl
@tsl_frames(update_applicant_details, os.path.join(TSL, "US-09_update_applicant_details.tsl"), [
    (1, lambda: (registry_with_one(), "NOONE-0009", 'email', "new@example.com"), ValueError),
    (2, lambda: (registry_with_one(), "NAYME-0001", 'first_name', "Meeta"), ValueError),
    (3, lambda: (registry_with_one(), "NAYME-0001", 'email', "new.example.com"), ValueError),
    (4, lambda: (registry_with_one(), "NAYME-0001", 'email', "new@example.com"), {'age': 24,
      'applicant_id': 'NAYME-0001',
      'email': 'new@example.com',
      'first_name': 'Meet',
      'last_name': 'Nayak',
      'loan_term_years': 5,
      'postcode': 'LE4 6PZ',
      'residential_status': 'RENTING',
      'years_at_address': 2}),
    (5, lambda: (registry_with_one(), "NAYME-0001", 'postcode', "LE1 7RH"), {'age': 24,
      'applicant_id': 'NAYME-0001',
      'email': 'meet@example.com',
      'first_name': 'Meet',
      'last_name': 'Nayak',
      'loan_term_years': 5,
      'postcode': 'LE1 7RH',
      'residential_status': 'RENTING',
      'years_at_address': 2}),
    (6, lambda: (registry_with_one(), "NAYME-0001", 'postcode', "le1 7rh"), {'age': 24,
      'applicant_id': 'NAYME-0001',
      'email': 'meet@example.com',
      'first_name': 'Meet',
      'last_name': 'Nayak',
      'loan_term_years': 5,
      'postcode': 'LE1 7RH',
      'residential_status': 'RENTING',
      'years_at_address': 2}),
    (7, lambda: (registry_with_one(), "NAYME-0001", 'residential_status', "HOMEOWNER"), {'age': 24,
      'applicant_id': 'NAYME-0001',
      'email': 'meet@example.com',
      'first_name': 'Meet',
      'last_name': 'Nayak',
      'loan_term_years': 5,
      'postcode': 'LE4 6PZ',
      'residential_status': 'HOMEOWNER',
      'years_at_address': 2}),
    (8, lambda: (registry_with_one(), "NAYME-0001", 'years_at_address', 4), {'age': 24,
      'applicant_id': 'NAYME-0001',
      'email': 'meet@example.com',
      'first_name': 'Meet',
      'last_name': 'Nayak',
      'loan_term_years': 5,
      'postcode': 'LE4 6PZ',
      'residential_status': 'RENTING',
      'years_at_address': 4}),
])
class TestUpdateApplicantDetailsFrames(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
