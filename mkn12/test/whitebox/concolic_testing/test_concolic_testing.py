"""Research component - Concolic Testing (concrete + symbolic).
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Each test is one concolic exploration:
  1. start from a concrete (random-looking) input and run it, recording the
     path it takes (bytecode trace, test_support.concolic.trace_path);
  2. write down the path condition (PC) of that run;
  3. negate the LAST predicate of the PC that has not been negated yet
     (depth-first search), keep the prefix, and solve for a new input;
  4. repeat until no unexplored branch is left.
Each ConcolicStep records the input, the observed PC and the predicate we
negated to get the next input. explore() asserts every step reaches a NEW
path and returns the expected result, and the test asserts the number of
distinct paths equals the number of feasible paths in the symbolic tree.
Tool: unittest + test_support.concolic (sys.settrace) + coverage.py.
"""

import json
import os
import tempfile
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
from mkn12.test.fixtures import InTempFolder, new_applicant, registry_with_one, stored_record
from test_support.concolic import ConcolicStep as Step
from test_support.concolic import explore


class TestValidateApplicantAge(unittest.TestCase):
    """US-01: 6 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((35, 10), "VALID",
                 "!(A<0) & !(T<1) & !(T>25) & !(A<18) & !(A+T>75)", "negate A+T>75"),
            Step((70, 10), "TOO_OLD_AT_MATURITY",
                 "!(A<0) & !(T<1) & !(T>25) & !(A<18) & (A+T>75)", "negate A<18"),
            Step((10, 10), "UNDERAGE", "!(A<0) & !(T<1) & !(T>25) & (A<18)", "negate T>25"),
            Step((10, 30), ValueError, "!(A<0) & !(T<1) & (T>25)", "negate T<1"),
            Step((10, 0), ValueError, "!(A<0) & (T<1)", "negate A<0"),
            Step((-1, 0), ValueError, "(A<0)", "nothing left to negate"),
        ]
        self.assertEqual(explore(self, validate_applicant_age, steps), 6)


class TestNormaliseUkPostcode(unittest.TestCase):
    """US-02: 8 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step(("LE1 7RH",), "LE1 7RH", "all checks pass", "negate inward[1:] letters"),
            Step(("LE1 7R1",), ValueError, "... & !inward[1:].isalpha()", "negate inward[0] digit"),
            Step(("LE1 ARH",), ValueError, "... & !inward[0].isdigit()", "negate outward.isalnum()"),
            Step(("L-1 7RH",), ValueError, "... & !outward.isalnum()", "negate outward[0].isalpha()"),
            Step(("1E1 7RH",), ValueError, "... & !outward[0].isalpha()", "negate len > 7"),
            Step(("LE11 7RHXX",), ValueError, "!None & !(len<5) & (len>7)", "negate len < 5"),
            Step(("LE1",), ValueError, "!None & (len<5)", "negate postcode is None"),
            Step((None,), ValueError, "postcode is None", "nothing left to negate"),
        ]
        self.assertEqual(explore(self, normalise_uk_postcode, steps), 8)


class TestValidateEmail(unittest.TestCase):
    """US-03: 9 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step(("kashish@uni.ac.uk",), True, "all checks pass", "negate trailing dot"),
            Step(("kashish@uni.ac.uk.",), False, "... & domain ends '.'", "negate leading dot"),
            Step(("kashish@.uni",), False, "... & domain starts '.'", "negate '.' in domain"),
            Step(("kashish@uni",), False, "... & '.' not in domain", "negate local non-empty"),
            Step(("@uni.ac.uk",), False, "... & local empty", "negate count('@') == 1"),
            Step(("kashish.uni.ac.uk",), False, "... & count('@') != 1", "negate len <= 254"),
            Step(("k" * 255,), False, "!empty & !space & len > 254", "negate no space"),
            Step(("k k@uni.ac.uk",), False, "!empty & ' ' in email", "negate non-empty"),
            Step(("",), False, "email empty", "nothing left to negate"),
        ]
        self.assertEqual(explore(self, validate_email, steps), 9)


class TestGenerateApplicantId(unittest.TestCase):
    """US-04: 6 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step(("Sai", "Chenagani", 15), "CHESA-0015", "... & !(len(L3) < 3)", "negate len(L3) < 3"),
            Step(("Sai", "Ng", 15), "NGXSA-0015", "... & len(L3) < 3", "negate seq > 9999"),
            Step(("Sai", "Ng", 10001), ValueError, "... & !(seq<1) & seq>9999", "negate seq < 1"),
            Step(("Sai", "Ng", -4), ValueError, "!noF & !noL & seq<1", "negate last name present"),
            Step(("Sai", "", -4), ValueError, "!noF & noL", "negate first name present"),
            Step(("", "", -4), ValueError, "noF", "nothing left to negate"),
        ]
        self.assertEqual(explore(self, generate_applicant_id, steps), 6)


class TestScoreResidentialStability(unittest.TestCase):
    """US-05: 6 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step(("RENTING", 1.5), 30, "!(Y<0) & known & !(Y>=5) & !(Y>=2) & !(Y<1)", "negate Y<1"),
            Step(("RENTING", 0.4), 20, "... & !(Y>=2) & (Y<1)", "negate Y>=2"),
            Step(("RENTING", 2.5), 50, "... & !(Y>=5) & (Y>=2)", "negate Y>=5"),
            Step(("RENTING", 9), 70, "!(Y<0) & known & (Y>=5)", "negate status known"),
            Step(("YURT", 9), ValueError, "!(Y<0) & unknown status", "negate Y<0"),
            Step(("YURT", -9), ValueError, "Y<0", "nothing left to negate"),
        ]
        self.assertEqual(explore(self, score_residential_stability, steps), 6)


def _two_records(second_email):
    registry = registry_with_one()
    registry["OTHER-0002"] = stored_record(applicant_id="OTHER-0002", email=second_email)
    return registry


class TestRegisterApplicant(unittest.TestCase):
    """US-06: 10 feasible paths (registry loop bounded to 2 iterations).

    Inputs are built fresh for every run because the function changes the
    registry.
    """

    def test_concolic_exploration(self):
        steps = [
            Step(lambda: ({}, new_applicant()), "NAYME-0001",
                 "!missing & email ok & len(R)=0 & age VALID", "negate age VALID"),
            Step(lambda: ({}, new_applicant(age=12)), ValueError,
                 "... & len(R)=0 & age not VALID", "negate len(R)>=1 (add a record)"),
            Step(lambda: (registry_with_one(), new_applicant()), ValueError,
                 "... & len(R)>=1 & dup1", "negate dup1"),
            Step(lambda: (registry_with_one(), new_applicant(email="q@q.com")), "NAYME-0002",
                 "... & !dup1 & len(R)<2 & age VALID", "negate age VALID"),
            Step(lambda: (registry_with_one(), new_applicant(email="q@q.com", age=99)), ValueError,
                 "... & !dup1 & len(R)<2 & age not VALID", "negate len(R)<2"),
            Step(lambda: (_two_records("w@w.com"), new_applicant(email="w@w.com")), ValueError,
                 "... & !dup1 & len(R)>=2 & dup2", "negate dup2"),
            Step(lambda: (_two_records("w@w.com"), new_applicant(email="q@q.com")), "NAYME-0003",
                 "... & !dup2 & age VALID", "negate age VALID"),
            Step(lambda: (_two_records("w@w.com"), new_applicant(email="q@q.com", age=8)),
                 ValueError, "... & !dup2 & age not VALID", "negate e-mail valid"),
            Step(lambda: ({}, new_applicant(email="q@")), ValueError,
                 "!missing & email invalid", "negate fields present"),
            Step(lambda: ({}, {"email": "q@q.com"}), ValueError, "missing fields",
                 "nothing left to negate"),
        ]
        self.assertEqual(explore(self, register_applicant, steps), 10)


_FOLDER = tempfile.mkdtemp(prefix="cst_conc_")
_MISSING = os.path.join(_FOLDER, "missing")


class TestSaveApplicants(InTempFolder, unittest.TestCase):
    """US-07: 8 feasible paths (folder existence is part of the input)."""

    def test_concolic_exploration(self):
        steps = [
            Step(lambda: (registry_with_one(), os.path.join(_FOLDER, "r.json")), 1,
                 "path & .json & has dir & dir exists", "negate dir exists"),
            Step(lambda: ({}, os.path.join(_MISSING, "r.json")), ValueError,
                 "path & .json & has dir & dir missing", "negate has dir"),
            Step(lambda: (registry_with_one(), "r.json"), 1, "path & .json & no dir part",
                 "negate .json"),
            Step(lambda: ({}, "r.txt"), 0, "path & !.json & .txt & no dir part", "negate no dir part"),
            Step(lambda: ({}, os.path.join(_FOLDER, "r.txt")), 0,
                 "path & .txt & has dir & dir exists", "negate dir exists"),
            Step(lambda: ({}, os.path.join(_MISSING, "r.txt")), ValueError,
                 "path & .txt & has dir & dir missing", "negate .txt"),
            Step(lambda: ({}, "r.csv"), ValueError, "path & !.json & !.txt", "negate path given"),
            Step(lambda: ({}, ""), ValueError, "path empty", "nothing left to negate"),
        ]
        self.assertEqual(explore(self, save_applicants, steps), 8)


def _file(name, text):
    path = os.path.join(_FOLDER, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


class TestLoadApplicants(unittest.TestCase):
    """US-08: 9 feasible paths (record loop bounded to 2 iterations)."""

    def test_concolic_exploration(self):
        one = json.dumps([{"applicant_id": "A"}])
        two = json.dumps([{"applicant_id": "A"}, {"applicant_id": "B"}])
        steps = [
            Step((_file("c1.json", one),), {"A": {"applicant_id": "A"}},
                 "exists & !blank & valid & list & n=1 & id1", "negate n<2 (add record)"),
            Step((_file("c2.json", two),),
                 {"A": {"applicant_id": "A"}, "B": {"applicant_id": "B"}},
                 "... & n=2 & id1 & id2", "negate id2"),
            Step((_file("c3.json", '[{"applicant_id": "A"}, {}]'),), ValueError,
                 "... & n>=2 & id1 & !id2", "negate id1"),
            Step((_file("c4.json", "[{}]"),), ValueError, "... & n>=1 & !id1", "negate n>=1"),
            Step((_file("c5.json", "[]"),), {}, "... & list & n=0", "negate is list"),
            Step((_file("c6.json", '{"a": 1}'),), ValueError, "... & valid & !list",
                 "negate JSON valid"),
            Step((_file("c7.json", "{{"),), ValueError, "exists & !blank & corrupt",
                 "negate not blank"),
            Step((_file("c8.json", "   "),), {}, "exists & blank", "negate exists"),
            Step((os.path.join(_FOLDER, "nothing.json"),), {}, "!exists", "nothing left to negate"),
        ]
        self.assertEqual(explore(self, load_applicants, steps), 9)


class TestUpdateApplicantDetails(unittest.TestCase):
    """US-09: 9 feasible paths."""

    def test_concolic_exploration(self):
        def args(field, value, registry=None):
            return lambda: (registry_with_one() if registry is None else registry,
                            "NAYME-0001", field, value)
        steps = [
            Step(args("years_at_address", 4), stored_record(years_at_address=4),
                 "found & editable & !email & !postcode & !status & !(V<0)", "negate V<0"),
            Step(args("years_at_address", -4), ValueError, "... & !status & V<0", "negate !status"),
            Step(args("residential_status", "mortgage"), stored_record(residential_status="MORTGAGE"),
                 "... & status & known", "negate known"),
            Step(args("residential_status", "shed"), ValueError, "... & status & unknown",
                 "negate !postcode"),
            Step(args("postcode", "ng1 5ft"), stored_record(postcode="NG1 5FT"), "... & postcode",
                 "negate !email"),
            Step(args("email", "x@x.com"), stored_record(email="x@x.com"), "... & email & valid",
                 "negate valid"),
            Step(args("email", "x@x"), ValueError, "... & email & invalid", "negate editable"),
            Step(args("surname", "X"), ValueError, "found & !editable", "negate found"),
            Step(args("email", "x@x.com", registry={}), ValueError, "!found",
                 "nothing left to negate"),
        ]
        self.assertEqual(explore(self, update_applicant_details, steps), 9)


if __name__ == "__main__":
    unittest.main()
