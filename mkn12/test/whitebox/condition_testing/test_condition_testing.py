"""White-box testing - Condition Testing (truth tables).
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique (Lab 9): every decision (if / elif / while) is split into its
simple conditions c1, c2, ... and the truth table of all 2^n combinations is
built. Each feasible combination is one test case; impossible combinations
are listed as infeasible with the reason. Each test runs the function under
test_support.truth_table, which evaluates every simple condition at the
decision line (ignoring short-circuiting) and checks that the claimed
combination really happened before checking the result.
Tool: unittest + coverage.py --branch.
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
from mkn12.test.fixtures import InTempFolder, file_with, json_file, missing_folder_path, registry_with_one, stored_record, temp_path
from test_support.truth_table import truth_table


# US-01 validate_applicant_age - 3 decision(s)
#   D1: age < 0 or loan_term_years < 1 or loan_term_years > MAX_LOAN_TERM_YEARS   [c1 = age < 0, c2 = loan_term_years < 1, c3 = loan_term_years > MAX_LOAN_TERM_YEARS]
#   D2: age < MIN_AGE   [c1 = age < MIN_AGE]
#   D3: age + loan_term_years > MAX_AGE_AT_MATURITY   [c1 = age + loan_term_years > MAX_AGE_AT_MATURITY]
@truth_table(validate_applicant_age, "D1", [
    ("TTF", (-9, 0), ValueError),
    ("TFT", (-1, 26), ValueError),
    ("TFF", (-1, 5), ValueError),
    ("FTF", (30, 0), ValueError),
    ("FFT", (7, 34), ValueError),
    ("FFF", (4, 6), 'UNDERAGE'),
], infeasible={
    "FTT": "the two conditions contradict: loan_term_years < 1 and loan_term_years > 25 cannot both be true",
    "TTT": "the two conditions contradict: loan_term_years < 1 and loan_term_years > 25 cannot both be true",
})
@truth_table(validate_applicant_age, "D2", [
    ("T", (4, 6), 'UNDERAGE'),
    ("F", (18, 1), 'VALID'),
])
@truth_table(validate_applicant_age, "D3", [
    ("T", (71, 5), 'TOO_OLD_AT_MATURITY'),
    ("F", (18, 1), 'VALID'),
])
class TestValidateApplicantAgeConditions(unittest.TestCase):
    pass


# US-02 normalise_uk_postcode - 4 decision(s)
#   D1: postcode is None   [c1 = postcode is None]
#   D2: len(compact) < 5 or len(compact) > 7   [c1 = len(compact) < 5, c2 = len(compact) > 7]
#   D3: not outward[0].isalpha() or not outward.isalnum()   [c1 = not outward[0].isalpha(), c2 = not outward.isalnum()]
#   D4: not inward[0].isdigit() or not inward[1:].isalpha()   [c1 = not inward[0].isdigit(), c2 = not inward[1:].isalpha()]
@truth_table(normalise_uk_postcode, "D1", [
    ("T", (None,), ValueError),
    ("F", ('',), ValueError),
])
@truth_table(normalise_uk_postcode, "D2", [
    ("TF", ('',), ValueError),
    ("FT", ('SW1AA1AA',), ValueError),
    ("FF", ('A11AA',), 'A1 1AA'),
], infeasible={
    "TT": "the two conditions contradict: len(compact) < 5 and len(compact) > 7 cannot both be true",
})
@truth_table(normalise_uk_postcode, "D3", [
    ("TT", ('#KTpO',), ValueError),
    ("TF", ('12345',), ValueError),
    ("FT", ('C#mrd',), ValueError),
    ("FF", ('A11AA',), 'A1 1AA'),
])
@truth_table(normalise_uk_postcode, "D4", [
    ("TT", ('loRv0',), ValueError),
    ("TF", ('ANOKa',), ValueError),
    ("FT", ('KM11p',), ValueError),
    ("FF", ('A11AA',), 'A1 1AA'),
])
class TestNormaliseUkPostcodeConditions(unittest.TestCase):
    pass


# US-03 validate_email - 4 decision(s)
#   D1: not email or " " in email or len(email) > MAX_EMAIL_LENGTH   [c1 = not email, c2 = " " in email, c3 = len(email) > MAX_EMAIL_LENGTH]
#   D2: email.count("@") != 1   [c1 = email.count("@") != 1]
#   D3: not local or "." not in domain   [c1 = not local, c2 = "." not in domain]
#   D4: domain.startswith(".") or domain.endswith(".")   [c1 = domain.startswith("."), c2 = domain.endswith(".")]
@truth_table(validate_email, "D1", [
    ("TFF", ('',), False),
    ("FTF", (' ',), False),
    ("FFT", ('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa@example.com',), False),
    ("FFF", ('a',), False),
    ("FTT", ("a b" + "x" * 260,), False),
], infeasible={
    "TFT": "c1 True means email is empty; an empty string has no space (c2 False) and length 0 (c3 False)",
    "TTF": "c1 True means email is empty; an empty string has no space (c2 False) and length 0 (c3 False)",
    "TTT": "c1 True means email is empty; an empty string has no space (c2 False) and length 0 (c3 False)",
})
@truth_table(validate_email, "D2", [
    ("T", ('a',), False),
    ("F", ('@',), False),
])
@truth_table(validate_email, "D3", [
    ("TT", ('@',), False),
    ("TF", ('@.y',), False),
    ("FT", ('h@',), False),
    ("FF", ('g@z.',), False),
])
@truth_table(validate_email, "D4", [
    ("TF", ('a@.com',), False),
    ("FT", ('g@z.',), False),
    ("FF", ('a@b.c',), True),
    ("TT", ("a@.b.",), False),
])
class TestValidateEmailConditions(unittest.TestCase):
    pass


# US-04 generate_applicant_id - 3 decision(s)
#   D1: not first_name or not last_name   [c1 = not first_name, c2 = not last_name]
#   D2: sequence < 1 or sequence > MAX_SEQUENCE   [c1 = sequence < 1, c2 = sequence > MAX_SEQUENCE]
#   D3: len(last_part) < 3   [c1 = len(last_part) < 3]
@truth_table(generate_applicant_id, "D1", [
    ("TT", ('', '', -4), ValueError),
    ("TF", ('', 'Li', 1), ValueError),
    ("FT", ('Sai', '', 42), ValueError),
    ("FF", ('pk', 'uU', 6), 'UUXPK-0006'),
])
@truth_table(generate_applicant_id, "D2", [
    ("TF", ('Jo', 'Li', 0), ValueError),
    ("FT", ('Sai', 'Ng', 10001), ValueError),
    ("FF", ('pk', 'uU', 6), 'UUXPK-0006'),
], infeasible={
    "TT": "the two conditions contradict: sequence < 1 and sequence > 9999 cannot both be true",
})
@truth_table(generate_applicant_id, "D3", [
    ("T", ('pk', 'uU', 6), 'UUXPK-0006'),
    ("F", ('A', 'Nayak', 5), 'NAYA-0005'),
])
class TestGenerateApplicantIdConditions(unittest.TestCase):
    pass


# US-05 score_residential_stability - 5 decision(s)
#   D1: years_at_address < 0   [c1 = years_at_address < 0]
#   D2: key not in RESIDENTIAL_BASE_POINTS   [c1 = key not in RESIDENTIAL_BASE_POINTS]
#   D3: years_at_address >= 5   [c1 = years_at_address >= 5]
#   D4: years_at_address >= 2   [c1 = years_at_address >= 2]
#   D5: years_at_address < 1   [c1 = years_at_address < 1]
@truth_table(score_residential_stability, "D1", [
    ("T", ('YURT', -9), ValueError),
    ("F", ('YURT', 9), ValueError),
])
@truth_table(score_residential_stability, "D2", [
    ("T", ('YURT', 9), ValueError),
    ("F", ('RENTING', 0), 20),
])
@truth_table(score_residential_stability, "D3", [
    ("T", ('RENTING', 5), 70),
    ("F", ('RENTING', 0), 20),
])
@truth_table(score_residential_stability, "D4", [
    ("T", ('RENTING', 2), 50),
    ("F", ('RENTING', 0), 20),
])
@truth_table(score_residential_stability, "D5", [
    ("T", ('RENTING', 0), 20),
    ("F", ('RENTING', 1), 30),
])
class TestScoreResidentialStabilityConditions(unittest.TestCase):
    pass


# US-06 register_applicant - 4 decision(s)
#   D1: missing   [c1 = missing]
#   D2: not ApplicantManager.validate_email(applicant["email"])   [c1 = not ApplicantManager.validate_email(applicant["email"])]
#   D3: existing["email"].lower() == applicant["email"].lower()   [c1 = existing["email"].lower() == applicant["email"].lower()]
#   D4: ApplicantManager.validate_applicant_age(applicant["age"], applicant["loan_term_years"]) != "VALID"   [c1 = ApplicantManager.validate_applicant_age(applicant["age"], applicant["loan_term_years"]) != "VALID"]
@truth_table(register_applicant, "D1", [
    ("T", ({}, {}), ValueError),
    ("F", ({},
         {'age': 24,
          'email': 'x',
          'first_name': 'Meet',
          'last_name': 'Nayak',
          'loan_term_years': 5,
          'postcode': 'le4 6pz',
          'residential_status': 'RENTING',
          'years_at_address': 2}), ValueError),
])
@truth_table(register_applicant, "D2", [
    ("T", ({},
         {'age': 24,
          'email': 'x',
          'first_name': 'Meet',
          'last_name': 'Nayak',
          'loan_term_years': 5,
          'postcode': 'le4 6pz',
          'residential_status': 'RENTING',
          'years_at_address': 2}), ValueError),
    ("F", ({},
         {'age': 17,
          'email': 'meet@example.com',
          'first_name': 'Meet',
          'last_name': 'Nayak',
          'loan_term_years': 1,
          'postcode': 'le4 6pz',
          'residential_status': 'RENTING',
          'years_at_address': 2}), ValueError),
])
@truth_table(register_applicant, "D3", [
    ("T", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         {'age': 24,
          'email': 'MEET@example.com',
          'first_name': 'Meet',
          'last_name': 'Nayak',
          'loan_term_years': 5,
          'postcode': 'le4 6pz',
          'residential_status': 'RENTING',
          'years_at_address': 2}), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         {'age': 5,
          'email': 'q@q.com',
          'first_name': 'Meet',
          'last_name': 'Nayak',
          'loan_term_years': 5,
          'postcode': 'le4 6pz',
          'residential_status': 'RENTING',
          'years_at_address': 2}), ValueError),
])
@truth_table(register_applicant, "D4", [
    ("T", ({},
         {'age': 17,
          'email': 'meet@example.com',
          'first_name': 'Meet',
          'last_name': 'Nayak',
          'loan_term_years': 1,
          'postcode': 'le4 6pz',
          'residential_status': 'RENTING',
          'years_at_address': 2}), ValueError),
    ("F", ({},
         {'age': 18,
          'email': 'meet@example.com',
          'first_name': 'Meet',
          'last_name': 'Nayak',
          'loan_term_years': 1,
          'postcode': 'le4 6pz',
          'residential_status': 'RENTING',
          'years_at_address': 2}), 'NAYME-0001'),
])
class TestRegisterApplicantConditions(unittest.TestCase):
    pass


# US-09 update_applicant_details - 8 decision(s)
#   D1: applicant_id not in registry   [c1 = applicant_id not in registry]
#   D2: field not in UPDATABLE_FIELDS   [c1 = field not in UPDATABLE_FIELDS]
#   D3: field == "email"   [c1 = field == "email"]
#   D4: not ApplicantManager.validate_email(value)   [c1 = not ApplicantManager.validate_email(value)]
#   D5: field == "postcode"   [c1 = field == "postcode"]
#   D6: field == "residential_status"   [c1 = field == "residential_status"]
#   D7: value.upper() not in RESIDENTIAL_BASE_POINTS   [c1 = value.upper() not in RESIDENTIAL_BASE_POINTS]
#   D8: value < 0   [c1 = value < 0]
@truth_table(update_applicant_details, "D1", [
    ("T", ({}, 'A', 'email', 'a@b.com'), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'age', 1), ValueError),
])
@truth_table(update_applicant_details, "D2", [
    ("T", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'age', 1), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'email', ''), ValueError),
])
@truth_table(update_applicant_details, "D3", [
    ("T", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'email', ''), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'postcode', 'nope'), ValueError),
])
@truth_table(update_applicant_details, "D4", [
    ("T", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'email', ''), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'email', 'a@b.co'), {'age': 24,
         'applicant_id': 'NAYME-0001',
         'email': 'a@b.co',
         'first_name': 'Meet',
         'last_name': 'Nayak',
         'loan_term_years': 5,
         'postcode': 'LE4 6PZ',
         'residential_status': 'RENTING',
         'years_at_address': 2}),
])
@truth_table(update_applicant_details, "D5", [
    ("T", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'postcode', 'nope'), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'years_at_address', 0), {'age': 24,
         'applicant_id': 'NAYME-0001',
         'email': 'meet@example.com',
         'first_name': 'Meet',
         'last_name': 'Nayak',
         'loan_term_years': 5,
         'postcode': 'LE4 6PZ',
         'residential_status': 'RENTING',
         'years_at_address': 0}),
])
@truth_table(update_applicant_details, "D6", [
    ("T", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'residential_status', 'x'), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'years_at_address', 0), {'age': 24,
         'applicant_id': 'NAYME-0001',
         'email': 'meet@example.com',
         'first_name': 'Meet',
         'last_name': 'Nayak',
         'loan_term_years': 5,
         'postcode': 'LE4 6PZ',
         'residential_status': 'RENTING',
         'years_at_address': 0}),
])
@truth_table(update_applicant_details, "D7", [
    ("T", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'residential_status', 'x'), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'residential_status', 'renting'), {'age': 24,
         'applicant_id': 'NAYME-0001',
         'email': 'meet@example.com',
         'first_name': 'Meet',
         'last_name': 'Nayak',
         'loan_term_years': 5,
         'postcode': 'LE4 6PZ',
         'residential_status': 'RENTING',
         'years_at_address': 2}),
])
@truth_table(update_applicant_details, "D8", [
    ("T", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'years_at_address', -1), ValueError),
    ("F", ({'NAYME-0001': {'age': 24,
                         'applicant_id': 'NAYME-0001',
                         'email': 'meet@example.com',
                         'first_name': 'Meet',
                         'last_name': 'Nayak',
                         'loan_term_years': 5,
                         'postcode': 'LE4 6PZ',
                         'residential_status': 'RENTING',
                         'years_at_address': 2}},
         'NAYME-0001', 'years_at_address', 0), {'age': 24,
         'applicant_id': 'NAYME-0001',
         'email': 'meet@example.com',
         'first_name': 'Meet',
         'last_name': 'Nayak',
         'loan_term_years': 5,
         'postcode': 'LE4 6PZ',
         'residential_status': 'RENTING',
         'years_at_address': 0}),
])
class TestUpdateApplicantDetailsConditions(unittest.TestCase):
    pass


# US-07 save_applicants - 3 decision(s); file paths are created fresh for every row
#   D1: not file_path   [c1 = not file_path]
#   D2: not (file_path.endswith(".json") or file_path.endswith(".txt"))
#       [c1 = file_path.endswith(".json"), c2 = file_path.endswith(".txt")]
#   D3: directory and not os.path.isdir(directory)   [c1 = directory, c2 = not os.path.isdir(directory)]
@truth_table(save_applicants, "D1", [
    ("T", lambda: ({}, ""), ValueError),
    ("F", lambda: (registry_with_one(), temp_path("a.json")), 1),
])
@truth_table(save_applicants, "D2", [
    ("TF", lambda: (registry_with_one(), temp_path("a.json")), 1),
    ("FT", lambda: (registry_with_one(), temp_path("a.txt")), 1),
    ("FF", lambda: ({}, temp_path("a.yaml")), ValueError),
], infeasible={
    "TT": "a file name cannot end with both .json and .txt",
})
@truth_table(save_applicants, "D3", [
    ("TT", lambda: ({}, missing_folder_path()), ValueError),
    ("TF", lambda: (registry_with_one(), temp_path("a.json")), 1),
    ("FT", lambda: (registry_with_one(), "applicants.txt"), 1),
], infeasible={
    "FF": "c1 False means the folder name is empty, and an empty name is never an existing folder, so c2 is True",
})
class TestSaveApplicantsConditions(InTempFolder, unittest.TestCase):
    pass


# US-08 load_applicants - 4 decision(s), each with one simple condition
#   D1: not os.path.exists(file_path)   D2: not content.strip()
#   D3: not isinstance(records, list)   D4: "applicant_id" not in record
@truth_table(load_applicants, "D1", [
    ("T", lambda: (temp_path("q.json"),), {}),
    ("F", lambda: (json_file([stored_record()]),), registry_with_one()),
])
@truth_table(load_applicants, "D2", [
    ("T", lambda: (file_with("\t"),), {}),
    ("F", lambda: (json_file([stored_record()]),), registry_with_one()),
])
@truth_table(load_applicants, "D3", [
    ("T", lambda: (file_with("null"),), ValueError),
    ("F", lambda: (json_file([stored_record()]),), registry_with_one()),
])
@truth_table(load_applicants, "D4", [
    ("T", lambda: (json_file([{"id": 1}]),), ValueError),
    ("F", lambda: (json_file([stored_record()]),), registry_with_one()),
])
class TestLoadApplicantsConditions(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
