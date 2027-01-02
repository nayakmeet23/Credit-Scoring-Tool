"""Integration tests for the shared backbone (service.py and cli.py).

These check that the four members' modules work together end to end. They
are not part of any member's technique packages.
Run:  python -m unittest discover -s integration_tests -t .
"""

import copy
import json
import os
import tempfile
import unittest

from credit_scoring import cli, service

SAMPLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "data", "sample_applicants.json")


def load_sample():
    with open(SAMPLE, encoding="utf-8") as handle:
        return {r["applicant_id"]: r for r in json.load(handle)}


class TestAssessApplication(unittest.TestCase):
    """End-to-end assessments of the four sample applicants."""

    def setUp(self):
        self.registry = load_sample()

    def assess(self, applicant_id, amount, term):
        record = self.registry[applicant_id]
        return service.assess_application(record, record["financial_profile"],
                                          {"amount": amount, "term_months": term})

    def test_strong_applicant_is_approved(self):
        result = self.assess("SHAPR-0001", 10000, 48)
        self.assertEqual(result["decision"], "APPROVE")
        self.assertEqual(result["risk_band"], "EXCELLENT")
        self.assertIn("APPROVED", result["report"])

    def test_fair_applicant_is_referred(self):
        result = self.assess("WALJA-0002", 6000, 36)
        self.assertEqual(result["decision"], "REFER")
        self.assertEqual(result["decline_reasons"], [])

    def test_adverse_applicant_is_declined_with_reasons(self):
        result = self.assess("KHAAI-0003", 15000, 60)
        self.assertEqual(result["decision"], "DECLINE")
        self.assertIn("ADVERSE_CREDIT_HISTORY", result["decline_reasons"])

    def test_young_applicant_small_loan(self):
        result = self.assess("LIXTO-0004", 2000, 24)
        self.assertEqual(result["decision"], "APPROVE")
        self.assertGreater(result["max_loan_amount"], 0)

    def test_very_poor_band_gets_no_rate(self):
        record = copy.deepcopy(self.registry["KHAAI-0003"])
        profile = record["financial_profile"]
        profile.update(missed_payments=10, defaults_count=5, is_bankrupt=True)
        result = service.assess_application(record, profile, {"amount": 5000, "term_months": 24})
        self.assertIsNone(result["interest_rate"])
        self.assertEqual(result["decision"], "DECLINE")

    def test_invalid_income_is_rejected(self):
        record = copy.deepcopy(self.registry["SHAPR-0001"])
        record["financial_profile"]["annual_income"] = -10
        with self.assertRaises(ValueError):
            service.assess_application(record, record["financial_profile"],
                                       {"amount": 5000, "term_months": 24})


class TestTextMenu(unittest.TestCase):
    """Drives the text menu with scripted input."""

    def run_menu(self, answers):
        path = os.path.join(tempfile.mkdtemp(prefix="cst_cli_"), "applicants.json")
        with open(SAMPLE, encoding="utf-8") as source, open(path, "w", encoding="utf-8") as target:
            target.write(source.read())
        feed = iter(answers)
        return cli.run(path, input_func=lambda prompt: next(feed)), path

    def test_assess_override_statistics_and_save(self):
        registry, path = self.run_menu([
            "2", "3", "WALJA-0002", "6000", "36",
            "5", "WALJA-0002", "APPROVE", "2", "Payslips verified by underwriter",
            "6", "7"])
        self.assertEqual(registry["WALJA-0002"]["last_assessment"]["decision"], "APPROVE")
        with open(path, encoding="utf-8") as handle:
            saved = json.load(handle)
        self.assertEqual(len(saved), 4)

    def test_register_update_and_bad_choice(self):
        registry, _ = self.run_menu([
            "1", "Kashish", "Nihlani", "kashish@example.com", "26", "le1 7rh", "5", "renting", "2",
            "4", "NIHKA-0005", "years_at_address", "3",
            "9", "3", "UNKNOWN", "7"])
        self.assertEqual(registry["NIHKA-0005"]["postcode"], "LE1 7RH")
        self.assertEqual(registry["NIHKA-0005"]["years_at_address"], 3)

    def test_errors_are_reported_not_crashing(self):
        registry, _ = self.run_menu(["5", "SHAPR-0001", "4", "SHAPR-0001", "age", "40", "7"])
        self.assertNotIn("last_assessment", registry["SHAPR-0001"])
        self.assertEqual(registry["SHAPR-0001"]["age"], 34)


if __name__ == "__main__":
    unittest.main()
