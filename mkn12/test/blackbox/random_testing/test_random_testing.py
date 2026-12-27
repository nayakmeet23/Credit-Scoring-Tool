"""Black-box testing - Random-Based Testing.
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique: inputs are generated at random from the whole input domain
(valid and invalid values). Because we cannot hand-write the expected
result for hundreds of random inputs, each test uses an ORACLE:
  - an independent re-statement of the specification, or
  - properties that must always hold (invariants, round trips).
A fixed seed makes every run repeatable, so a failure can be reproduced.
Tool: Python unittest + the standard random module.
The tests Pynguin generated with its RANDOM algorithm (Lab 9) are in
test_pynguin_random.py in this package.
"""

import random
import string
import unittest

from credit_scoring.applicant import ApplicantManager, RESIDENTIAL_BASE_POINTS
generate_applicant_id = ApplicantManager.generate_applicant_id
load_applicants = ApplicantManager.load_applicants
normalise_uk_postcode = ApplicantManager.normalise_uk_postcode
register_applicant = ApplicantManager.register_applicant
save_applicants = ApplicantManager.save_applicants
score_residential_stability = ApplicantManager.score_residential_stability
update_applicant_details = ApplicantManager.update_applicant_details
validate_applicant_age = ApplicantManager.validate_applicant_age
validate_email = ApplicantManager.validate_email
from mkn12.test.fixtures import new_applicant, registry_with_one, temp_path

SEED = 7095
RUNS = 300


def random_text(rng, alphabet, low, high):
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(low, high)))


class TestValidateApplicantAge(unittest.TestCase):
    """US-01: oracle = specification re-stated independently."""

    def test_random_ages_and_terms(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            age, term = rng.randint(-20, 110), rng.randint(-5, 35)
            if age < 0 or not 1 <= term <= 25:
                with self.assertRaises(ValueError):
                    validate_applicant_age(age, term)
                continue
            expected = "UNDERAGE" if age < 18 else (
                "TOO_OLD_AT_MATURITY" if age + term > 75 else "VALID")
            self.assertEqual(validate_applicant_age(age, term), expected, (age, term))


if __name__ == "__main__":
    unittest.main()
