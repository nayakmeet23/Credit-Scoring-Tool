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


class TestNormaliseUkPostcode(unittest.TestCase):
    """US-02: oracle = properties of a normalised postcode."""

    def test_random_strings(self):
        rng = random.Random(SEED)
        alphabet = string.ascii_letters + string.digits + " -#"
        for _ in range(RUNS):
            raw = random_text(rng, alphabet, 0, 10)
            try:
                result = normalise_uk_postcode(raw)
            except ValueError:
                continue
            compact = raw.replace(" ", "").upper()
            self.assertEqual(result, result.upper())
            self.assertEqual(result[-4], " ")
            self.assertEqual(result.replace(" ", ""), compact)
            self.assertTrue(result[-3].isdigit() and result[-2:].isalpha())

    def test_random_valid_postcodes_are_accepted(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            outward = rng.choice(string.ascii_uppercase) + random_text(
                rng, string.ascii_uppercase + string.digits, 1, 3)
            inward = rng.choice(string.digits) + random_text(rng, string.ascii_uppercase, 2, 2)
            self.assertEqual(normalise_uk_postcode((outward + inward).lower()),
                             outward + " " + inward)


class TestValidateEmail(unittest.TestCase):
    """US-03: oracle = whenever True is returned all rules must hold."""

    def test_random_addresses(self):
        rng = random.Random(SEED)
        alphabet = string.ascii_lowercase + "@. "
        accepted = 0
        for _ in range(RUNS * 3):
            email = random_text(rng, alphabet, 0, 12)
            if not validate_email(email):
                continue
            accepted += 1
            local, domain = email.split("@")
            self.assertNotIn(" ", email)
            self.assertTrue(local)
            self.assertIn(".", domain)
            self.assertFalse(domain.startswith(".") or domain.endswith("."))
        self.assertGreater(accepted, 0, "random generator never produced a valid e-mail")


class TestGenerateApplicantId(unittest.TestCase):
    """US-04: oracle = format and content properties of the id."""

    def test_random_names_and_sequences(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            first = random_text(rng, string.ascii_letters, 0, 8)
            last = random_text(rng, string.ascii_letters, 0, 8)
            sequence = rng.randint(-10, 10010)
            if not first or not last or not 1 <= sequence <= 9999:
                with self.assertRaises(ValueError):
                    generate_applicant_id(first, last, sequence)
                continue
            result = generate_applicant_id(first, last, sequence)
            letters, number = result.split("-")
            self.assertEqual(int(number), sequence)
            self.assertEqual(len(number), 4)
            self.assertTrue(letters.startswith(last.upper()[:3]))
            self.assertTrue(letters[3:] == first.upper()[:2])


class TestScoreResidentialStability(unittest.TestCase):
    """US-05: oracle = independent table lookup + adjustment."""

    def test_random_status_and_years(self):
        rng = random.Random(SEED)
        statuses = list(RESIDENTIAL_BASE_POINTS) + ["boat", "renting", "Hostel"]
        for _ in range(RUNS):
            status = rng.choice(statuses)
            years = round(rng.uniform(-3, 12), 2)
            if years < 0 or status.upper() not in RESIDENTIAL_BASE_POINTS:
                with self.assertRaises(ValueError):
                    score_residential_stability(status, years)
                continue
            adjustment = 40 if years >= 5 else 20 if years >= 2 else 0 if years >= 1 else -10
            self.assertEqual(score_residential_stability(status, years),
                             RESIDENTIAL_BASE_POINTS[status.upper()] + adjustment)


class TestRegisterApplicant(unittest.TestCase):
    """US-06: oracle = registry invariants after each random registration."""

    def test_random_registrations(self):
        rng = random.Random(SEED)
        registry = {}
        for number in range(RUNS):
            applicant = new_applicant(
                first_name=random_text(rng, string.ascii_letters, 1, 6),
                last_name=random_text(rng, string.ascii_letters, 1, 8),
                email=rng.choice(["user{}@example.com", "bad{}", "user{}@example.com"]).format(
                    rng.randint(0, 60)),
                age=rng.randint(10, 90),
                loan_term_years=rng.randint(1, 25))
            size_before = len(registry)
            try:
                applicant_id = register_applicant(registry, applicant)
            except ValueError:
                self.assertEqual(len(registry), size_before)
                continue
            self.assertEqual(len(registry), size_before + 1)
            self.assertEqual(registry[applicant_id]["email"], applicant["email"])
            emails = [r["email"].lower() for r in registry.values()]
            self.assertEqual(len(emails), len(set(emails)), "duplicate e-mails stored")


class TestSaveAndLoadRoundTrip(unittest.TestCase):
    """US-07 and US-08: oracle = load(save(registry)) == registry."""

    def test_random_registries_round_trip(self):
        rng = random.Random(SEED)
        for _ in range(40):
            registry = {}
            for n in range(rng.randint(0, 6)):
                applicant_id = "R{:04d}".format(n)
                registry[applicant_id] = {"applicant_id": applicant_id,
                                          "age": rng.randint(18, 70),
                                          "email": "r{}@example.com".format(n)}
            path = temp_path(rng.choice(["data.json", "data.txt"]))
            self.assertEqual(save_applicants(registry, path), len(registry))
            self.assertEqual(load_applicants(path), registry)


class TestUpdateApplicantDetails(unittest.TestCase):
    """US-09: oracle = either the field changes as specified or ValueError and no change."""

    def test_random_updates(self):
        rng = random.Random(SEED)
        choices = [("email", ["new@example.com", "broken", ""]),
                   ("postcode", ["le1 7rh", "nope"]),
                   ("residential_status", ["homeowner", "boat"]),
                   ("years_at_address", [3, -1, 0]),
                   ("age", [40])]
        for _ in range(RUNS):
            registry = registry_with_one()
            field, values = rng.choice(choices)
            value = rng.choice(values)
            before = dict(registry["NAYME-0001"])
            try:
                record = update_applicant_details(registry, "NAYME-0001", field, value)
            except ValueError:
                self.assertEqual(registry["NAYME-0001"], before)
                continue
            for key in before:
                if key != field:
                    self.assertEqual(record[key], before[key])


if __name__ == "__main__":
    unittest.main()
