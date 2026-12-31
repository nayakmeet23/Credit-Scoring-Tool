"""Research component - Symbolic Execution.
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Each function is executed with symbolic inputs. Every branch forks the
execution and adds its predicate to the path condition (PC); every leaf of
the symbolic execution tree is listed below as a SymbolicPath with:
  - the PC, written over the input symbols (atomic conditions separately,
    because Python short-circuits "and"/"or"),
  - concrete inputs that satisfy the PC (we act as the constraint solver),
  - the expected result from the specification.
Loops are unrolled up to 2 iterations (bounded symbolic execution).
The tests check that the inputs satisfy each PC and that the function
returns the expected result. tools/render_symbolic_trees.py draws the
trees into docs/symbolic_trees/mkn12/.
Tool: unittest + test_support.symbolic (and coverage.py).
"""

import json
import os
import tempfile
import unittest

from credit_scoring.applicant import ApplicantManager, REQUIRED_FIELDS, RESIDENTIAL_BASE_POINTS, UPDATABLE_FIELDS
generate_applicant_id = ApplicantManager.generate_applicant_id
load_applicants = ApplicantManager.load_applicants
normalise_uk_postcode = ApplicantManager.normalise_uk_postcode
register_applicant = ApplicantManager.register_applicant
save_applicants = ApplicantManager.save_applicants
score_residential_stability = ApplicantManager.score_residential_stability
update_applicant_details = ApplicantManager.update_applicant_details
validate_applicant_age = ApplicantManager.validate_applicant_age
validate_email = ApplicantManager.validate_email
from mkn12.test.fixtures import InTempFolder, new_applicant, registry_with_one, stored_record
from test_support.symbolic import SymbolicPath as P
from test_support.symbolic import symbolic_cases


# --------------------------------------------------------------------------
# US-01 validate_applicant_age(age, loan_term_years)    symbols: age, term
# --------------------------------------------------------------------------
NEG, LOW, HIGH = "age < 0", "loan_term_years < 1", "loan_term_years > 25"
MINOR, OLD = "age < 18", "age + loan_term_years > 75"
AGE_PATHS = [
    P("P1", [(NEG, True)], {"age": -1, "loan_term_years": 5}, ValueError),
    P("P2", [(NEG, False), (LOW, True)], {"age": 30, "loan_term_years": 0}, ValueError),
    P("P3", [(NEG, False), (LOW, False), (HIGH, True)], {"age": 30, "loan_term_years": 26},
      ValueError),
    P("P4", [(NEG, False), (LOW, False), (HIGH, False), (MINOR, True)],
      {"age": 17, "loan_term_years": 5}, "UNDERAGE"),
    P("P5", [(NEG, False), (LOW, False), (HIGH, False), (MINOR, False), (OLD, True)],
      {"age": 70, "loan_term_years": 10}, "TOO_OLD_AT_MATURITY"),
    P("P6", [(NEG, False), (LOW, False), (HIGH, False), (MINOR, False), (OLD, False)],
      {"age": 30, "loan_term_years": 10}, "VALID"),
]


@symbolic_cases(validate_applicant_age, AGE_PATHS, ["age", "loan_term_years"])
class TestValidateApplicantAge(unittest.TestCase):
    pass


# --------------------------------------------------------------------------
# US-02 normalise_uk_postcode(postcode)
# compact = postcode without spaces, upper-case; outward = compact[:-3]
# --------------------------------------------------------------------------
POSTCODE_HELPERS = {
    "compact": lambda p: p.replace(" ", "").upper(),
    "outward": lambda p: p.replace(" ", "").upper()[:-3],
    "inward": lambda p: p.replace(" ", "").upper()[-3:],
}
NONE = "postcode is None"
SHORT, LONG = "len(compact(postcode)) < 5", "len(compact(postcode)) > 7"
FIRST, ALNUM = "not outward(postcode)[0].isalpha()", "not outward(postcode).isalnum()"
DIGIT, LETTERS = "not inward(postcode)[0].isdigit()", "not inward(postcode)[1:].isalpha()"
OK_SO_FAR = [(NONE, False), (SHORT, False), (LONG, False)]
POSTCODE_PATHS = [
    P("P1", [(NONE, True)], {"postcode": None}, ValueError),
    P("P2", [(NONE, False), (SHORT, True)], {"postcode": "LE1"}, ValueError),
    P("P3", [(NONE, False), (SHORT, False), (LONG, True)], {"postcode": "LE11 7RHX"}, ValueError),
    P("P4", OK_SO_FAR + [(FIRST, True)], {"postcode": "1E1 7RH"}, ValueError),
    P("P5", OK_SO_FAR + [(FIRST, False), (ALNUM, True)], {"postcode": "L-1 7RH"}, ValueError),
    P("P6", OK_SO_FAR + [(FIRST, False), (ALNUM, False), (DIGIT, True)],
      {"postcode": "LE1 ARH"}, ValueError),
    P("P7", OK_SO_FAR + [(FIRST, False), (ALNUM, False), (DIGIT, False), (LETTERS, True)],
      {"postcode": "LE1 77H"}, ValueError),
    P("P8", OK_SO_FAR + [(FIRST, False), (ALNUM, False), (DIGIT, False), (LETTERS, False)],
      {"postcode": "le1 7rh"}, "LE1 7RH", symbolic_output="outward + ' ' + inward"),
]


@symbolic_cases(normalise_uk_postcode, POSTCODE_PATHS, ["postcode"], POSTCODE_HELPERS)
class TestNormaliseUkPostcode(unittest.TestCase):
    pass


# --------------------------------------------------------------------------
# US-03 validate_email(email)
# --------------------------------------------------------------------------
EMAIL_HELPERS = {"local": lambda e: e.split("@")[0], "domain": lambda e: e.split("@")[1]}
EMPTY, SPACE, LENGTH = "not email", "' ' in email", "len(email) > 254"
AT = "email.count('@') != 1"
NO_LOCAL, NO_DOT = "not local(email)", "'.' not in domain(email)"
LEAD, TRAIL = "domain(email).startswith('.')", "domain(email).endswith('.')"
BASIC_OK = [(EMPTY, False), (SPACE, False), (LENGTH, False), (AT, False)]
EMAIL_PATHS = [
    P("P1", [(EMPTY, True)], {"email": ""}, False),
    P("P2", [(EMPTY, False), (SPACE, True)], {"email": "a b@c.com"}, False),
    P("P3", [(EMPTY, False), (SPACE, False), (LENGTH, True)], {"email": "a" * 255}, False),
    P("P4", [(EMPTY, False), (SPACE, False), (LENGTH, False), (AT, True)], {"email": "ac.com"},
      False),
    P("P5", BASIC_OK + [(NO_LOCAL, True)], {"email": "@c.com"}, False),
    P("P6", BASIC_OK + [(NO_LOCAL, False), (NO_DOT, True)], {"email": "a@com"}, False),
    P("P7", BASIC_OK + [(NO_LOCAL, False), (NO_DOT, False), (LEAD, True)], {"email": "a@.com"},
      False),
    P("P8", BASIC_OK + [(NO_LOCAL, False), (NO_DOT, False), (LEAD, False), (TRAIL, True)],
      {"email": "a@c.com."}, False),
    P("P9", BASIC_OK + [(NO_LOCAL, False), (NO_DOT, False), (LEAD, False), (TRAIL, False)],
      {"email": "a@c.com"}, True),
]


@symbolic_cases(validate_email, EMAIL_PATHS, ["email"], EMAIL_HELPERS)
class TestValidateEmail(unittest.TestCase):
    pass


# --------------------------------------------------------------------------
# US-04 generate_applicant_id(first_name, last_name, sequence)
# --------------------------------------------------------------------------
NO_FIRST, NO_LAST = "not first_name", "not last_name"
SEQ_LOW, SEQ_HIGH = "sequence < 1", "sequence > 9999"
PAD = "len(last_name.strip().upper()[:3]) < 3"
NAMES_OK = [(NO_FIRST, False), (NO_LAST, False), (SEQ_LOW, False), (SEQ_HIGH, False)]
ID_PATHS = [
    P("P1", [(NO_FIRST, True)], {"first_name": "", "last_name": "Nayak", "sequence": 1},
      ValueError),
    P("P2", [(NO_FIRST, False), (NO_LAST, True)],
      {"first_name": "Meet", "last_name": "", "sequence": 1}, ValueError),
    P("P3", [(NO_FIRST, False), (NO_LAST, False), (SEQ_LOW, True)],
      {"first_name": "Meet", "last_name": "Nayak", "sequence": 0}, ValueError),
    P("P4", [(NO_FIRST, False), (NO_LAST, False), (SEQ_LOW, False), (SEQ_HIGH, True)],
      {"first_name": "Meet", "last_name": "Nayak", "sequence": 10000}, ValueError),
    P("P5", NAMES_OK + [(PAD, True)], {"first_name": "Jo", "last_name": "Li", "sequence": 7},
      "LIXJO-0007", symbolic_output="L[:3]+'X'*(3-len) + F[:2] + '-' + seq"),
    P("P6", NAMES_OK + [(PAD, False)], {"first_name": "Meet", "last_name": "Nayak", "sequence": 7},
      "NAYME-0007", symbolic_output="L[:3] + F[:2] + '-' + seq"),
]


@symbolic_cases(generate_applicant_id, ID_PATHS, ["first_name", "last_name", "sequence"])
class TestGenerateApplicantId(unittest.TestCase):
    pass


# --------------------------------------------------------------------------
# US-05 score_residential_stability(status, years_at_address)
# --------------------------------------------------------------------------
RES_HELPERS = {"BASE": RESIDENTIAL_BASE_POINTS}
Y_NEG, UNKNOWN = "years_at_address < 0", "status.upper() not in BASE"
GE5, GE2, LT1 = "years_at_address >= 5", "years_at_address >= 2", "years_at_address < 1"
RES_OK = [(Y_NEG, False), (UNKNOWN, False)]
RES_PATHS = [
    P("P1", [(Y_NEG, True)], {"status": "RENTING", "years_at_address": -1}, ValueError),
    P("P2", [(Y_NEG, False), (UNKNOWN, True)], {"status": "BOAT", "years_at_address": 1},
      ValueError),
    P("P3", RES_OK + [(GE5, True)], {"status": "HOMEOWNER", "years_at_address": 6}, 100,
      symbolic_output="BASE[S] + 40"),
    P("P4", RES_OK + [(GE5, False), (GE2, True)], {"status": "RENTING", "years_at_address": 3}, 50,
      symbolic_output="BASE[S] + 20"),
    P("P5", RES_OK + [(GE5, False), (GE2, False), (LT1, True)],
      {"status": "MORTGAGE", "years_at_address": 0.5}, 40, symbolic_output="BASE[S] - 10"),
    P("P6", RES_OK + [(GE5, False), (GE2, False), (LT1, False)],
      {"status": "WITH_PARENTS", "years_at_address": 1}, 20, symbolic_output="BASE[S]"),
]


@symbolic_cases(score_residential_stability, RES_PATHS, ["status", "years_at_address"],
                RES_HELPERS)
class TestScoreResidentialStability(unittest.TestCase):
    pass


# --------------------------------------------------------------------------
# US-06 register_applicant(registry, applicant) - loop unrolled to 2 iterations
# --------------------------------------------------------------------------
def _two_records(second_email):
    registry = registry_with_one()
    registry["OTHER-0002"] = stored_record(applicant_id="OTHER-0002", email=second_email)
    return registry


REG_HELPERS = {"REQUIRED_FIELDS": REQUIRED_FIELDS, "validate_email": validate_email,
               "validate_applicant_age": validate_applicant_age}
MISSING = "[f for f in REQUIRED_FIELDS if f not in applicant] != []"
BAD_EMAIL = "not validate_email(applicant['email'])"
IT1, IT2, IT3 = "len(registry) >= 1", "len(registry) >= 2", "len(registry) >= 3"
DUP1 = "list(registry.values())[0]['email'].lower() == applicant['email'].lower()"
DUP2 = "list(registry.values())[1]['email'].lower() == applicant['email'].lower()"
BAD_AGE = "validate_applicant_age(applicant['age'], applicant['loan_term_years']) != 'VALID'"
START = [(MISSING, False), (BAD_EMAIL, False)]
REG_PATHS = [
    P("P1", [(MISSING, True)], {"registry": {}, "applicant": {"age": 30}}, ValueError),
    P("P2", [(MISSING, False), (BAD_EMAIL, True)],
      {"registry": {}, "applicant": new_applicant(email="bad")}, ValueError),
    P("P3", START + [(IT1, False), (BAD_AGE, True)],
      {"registry": {}, "applicant": new_applicant(age=10)}, ValueError),
    P("P4", START + [(IT1, False), (BAD_AGE, False)],
      {"registry": {}, "applicant": new_applicant()}, "NAYME-0001"),
    P("P5", START + [(IT1, True), (DUP1, True)],
      {"registry": registry_with_one(), "applicant": new_applicant()}, ValueError),
    P("P6", START + [(IT1, True), (DUP1, False), (IT2, False), (BAD_AGE, True)],
      {"registry": registry_with_one(), "applicant": new_applicant(email="x@y.com", age=90)},
      ValueError),
    P("P7", START + [(IT1, True), (DUP1, False), (IT2, False), (BAD_AGE, False)],
      {"registry": registry_with_one(), "applicant": new_applicant(email="x@y.com")},
      "NAYME-0002"),
    P("P8", START + [(IT1, True), (DUP1, False), (IT2, True), (DUP2, True)],
      {"registry": _two_records("x@y.com"), "applicant": new_applicant(email="X@y.com")},
      ValueError),
    P("P9", START + [(IT1, True), (DUP1, False), (IT2, True), (DUP2, False), (IT3, False),
                     (BAD_AGE, True)],
      {"registry": _two_records("x@y.com"), "applicant": new_applicant(email="z@y.com", age=1)},
      ValueError),
    P("P10", START + [(IT1, True), (DUP1, False), (IT2, True), (DUP2, False), (IT3, False),
                      (BAD_AGE, False)],
      {"registry": _two_records("x@y.com"), "applicant": new_applicant(email="z@y.com")},
      "NAYME-0003"),
]


@symbolic_cases(register_applicant, REG_PATHS, ["registry", "applicant"], REG_HELPERS)
class TestRegisterApplicant(unittest.TestCase):
    pass


# --------------------------------------------------------------------------
# US-07 save_applicants(registry, file_path) - the file system is part of the
# symbolic state (does the folder exist?)
# --------------------------------------------------------------------------
_FOLDER = tempfile.mkdtemp(prefix="cst_sym_")
_MISSING = os.path.join(_FOLDER, "missing")
SAVE_HELPERS = {"os": os}
EMPTY_PATH = "not file_path"
JSON, TXT = "file_path.endswith('.json')", "file_path.endswith('.txt')"
HAS_DIR, NO_DIR = "os.path.dirname(file_path) != ''", "not os.path.isdir(os.path.dirname(file_path))"
SAVE_PATHS = [
    P("P1", [(EMPTY_PATH, True)], {"registry": {}, "file_path": ""}, ValueError),
    P("P2", [(EMPTY_PATH, False), (JSON, False), (TXT, False)],
      {"registry": {}, "file_path": "a.csv"}, ValueError),
    P("P3", [(EMPTY_PATH, False), (JSON, True), (HAS_DIR, False)],
      {"registry": registry_with_one(), "file_path": "a.json"}, 1, symbolic_output="len(R)"),
    P("P4", [(EMPTY_PATH, False), (JSON, True), (HAS_DIR, True), (NO_DIR, False)],
      {"registry": registry_with_one(), "file_path": os.path.join(_FOLDER, "a.json")}, 1,
      symbolic_output="len(R)"),
    P("P5", [(EMPTY_PATH, False), (JSON, True), (HAS_DIR, True), (NO_DIR, True)],
      {"registry": {}, "file_path": os.path.join(_MISSING, "a.json")}, ValueError),
    P("P6", [(EMPTY_PATH, False), (JSON, False), (TXT, True), (HAS_DIR, False)],
      {"registry": {}, "file_path": "a.txt"}, 0, symbolic_output="len(R)"),
    P("P7", [(EMPTY_PATH, False), (JSON, False), (TXT, True), (HAS_DIR, True), (NO_DIR, False)],
      {"registry": {}, "file_path": os.path.join(_FOLDER, "a.txt")}, 0,
      symbolic_output="len(R)"),
    P("P8", [(EMPTY_PATH, False), (JSON, False), (TXT, True), (HAS_DIR, True), (NO_DIR, True)],
      {"registry": {}, "file_path": os.path.join(_MISSING, "a.txt")}, ValueError),
]


@symbolic_cases(save_applicants, SAVE_PATHS, ["registry", "file_path"], SAVE_HELPERS)
class TestSaveApplicants(InTempFolder, unittest.TestCase):
    pass


# --------------------------------------------------------------------------
# US-08 load_applicants(file_path) - file content is a symbolic input
# --------------------------------------------------------------------------
def _write(name, text):
    path = os.path.join(_FOLDER, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def _read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def _corrupt(path):
    try:
        json.loads(_read(path))
        return False
    except ValueError:
        return True


LOAD_HELPERS = {"os": os, "read": _read, "corrupt": _corrupt,
                "records": lambda path: json.loads(_read(path))}
NOT_EXISTS, BLANK = "not os.path.exists(file_path)", "not read(file_path).strip()"
CORRUPT, NOT_LIST = "corrupt(file_path)", "not isinstance(records(file_path), list)"
R1, R2, R3 = ("len(records(file_path)) >= 1", "len(records(file_path)) >= 2",
              "len(records(file_path)) >= 3")
NOID1 = "'applicant_id' not in records(file_path)[0]"
NOID2 = "'applicant_id' not in records(file_path)[1]"
VALID_JSON = [(NOT_EXISTS, False), (BLANK, False), (CORRUPT, False), (NOT_LIST, False)]
LOAD_PATHS = [
    P("P1", [(NOT_EXISTS, True)], {"file_path": os.path.join(_FOLDER, "none.json")}, {}),
    P("P2", [(NOT_EXISTS, False), (BLANK, True)], {"file_path": _write("blank.json", " ")}, {}),
    P("P3", [(NOT_EXISTS, False), (BLANK, False), (CORRUPT, True)],
      {"file_path": _write("bad.json", "[{")}, ValueError),
    P("P4", [(NOT_EXISTS, False), (BLANK, False), (CORRUPT, False), (NOT_LIST, True)],
      {"file_path": _write("obj.json", "{}")}, ValueError),
    P("P5", VALID_JSON + [(R1, False)], {"file_path": _write("empty.json", "[]")}, {}),
    P("P6", VALID_JSON + [(R1, True), (NOID1, False), (R2, False)],
      {"file_path": _write("one.json", '[{"applicant_id": "A"}]')},
      {"A": {"applicant_id": "A"}}),
    P("P7", VALID_JSON + [(R1, True), (NOID1, True)],
      {"file_path": _write("noid.json", '[{"x": 1}]')}, ValueError),
    P("P8", VALID_JSON + [(R1, True), (NOID1, False), (R2, True), (NOID2, False), (R3, False)],
      {"file_path": _write("two.json", '[{"applicant_id": "A"}, {"applicant_id": "B"}]')},
      {"A": {"applicant_id": "A"}, "B": {"applicant_id": "B"}}),
    P("P9", VALID_JSON + [(R1, True), (NOID1, False), (R2, True), (NOID2, True)],
      {"file_path": _write("noid2.json", '[{"applicant_id": "A"}, {}]')}, ValueError),
]


@symbolic_cases(load_applicants, LOAD_PATHS, ["file_path"], LOAD_HELPERS)
class TestLoadApplicants(unittest.TestCase):
    pass


# --------------------------------------------------------------------------
# US-09 update_applicant_details(registry, applicant_id, field, value)
# --------------------------------------------------------------------------
UPD_HELPERS = {"UPDATABLE_FIELDS": UPDATABLE_FIELDS, "validate_email": validate_email,
               "BASE": RESIDENTIAL_BASE_POINTS}
NO_ID, NOT_EDITABLE = "applicant_id not in registry", "field not in UPDATABLE_FIELDS"
IS_EMAIL, BAD_MAIL = "field == 'email'", "not validate_email(value)"
IS_POST, IS_STATUS = "field == 'postcode'", "field == 'residential_status'"
BAD_STATUS, NEG_YEARS = "value.upper() not in BASE", "value < 0"
FOUND = [(NO_ID, False), (NOT_EDITABLE, False)]
NOT_EMAIL_OR_POST = FOUND + [(IS_EMAIL, False), (IS_POST, False)]


def _upd(field, value):
    return {"registry": registry_with_one(), "applicant_id": "NAYME-0001", "field": field,
            "value": value}


UPD_PATHS = [
    P("P1", [(NO_ID, True)],
      {"registry": {}, "applicant_id": "NAYME-0001", "field": "email", "value": "a@b.com"},
      ValueError),
    P("P2", [(NO_ID, False), (NOT_EDITABLE, True)], _upd("age", 40), ValueError),
    P("P3", FOUND + [(IS_EMAIL, True), (BAD_MAIL, True)], _upd("email", "nope"), ValueError),
    P("P4", FOUND + [(IS_EMAIL, True), (BAD_MAIL, False)], _upd("email", "ok@ok.com"),
      stored_record(email="ok@ok.com"), symbolic_output="R[id] with email = V"),
    P("P5", FOUND + [(IS_EMAIL, False), (IS_POST, True)], _upd("postcode", "le1 7rh"),
      stored_record(postcode="LE1 7RH"), symbolic_output="R[id] with postcode = norm(V)"),
    P("P6", NOT_EMAIL_OR_POST + [(IS_STATUS, True), (BAD_STATUS, True)],
      _upd("residential_status", "tent"), ValueError),
    P("P7", NOT_EMAIL_OR_POST + [(IS_STATUS, True), (BAD_STATUS, False)],
      _upd("residential_status", "homeowner"), stored_record(residential_status="HOMEOWNER"),
      symbolic_output="R[id] with status = upper(V)"),
    P("P8", NOT_EMAIL_OR_POST + [(IS_STATUS, False), (NEG_YEARS, True)],
      _upd("years_at_address", -1), ValueError),
    P("P9", NOT_EMAIL_OR_POST + [(IS_STATUS, False), (NEG_YEARS, False)],
      _upd("years_at_address", 8), stored_record(years_at_address=8),
      symbolic_output="R[id] with years = V"),
]


@symbolic_cases(update_applicant_details, UPD_PATHS,
                ["registry", "applicant_id", "field", "value"], UPD_HELPERS)
class TestUpdateApplicantDetails(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
