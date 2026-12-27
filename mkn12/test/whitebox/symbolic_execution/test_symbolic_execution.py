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


if __name__ == "__main__":
    unittest.main()
