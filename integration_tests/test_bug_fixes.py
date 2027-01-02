"""Regression tests for the defects found in the code review of 27-31 Dec 2026.

Each test reproduces one defect in the shared backbone (service.py, cli.py)
and checks the fixed behaviour. Issue numbers refer to the GitHub issues.
Run:  python -m unittest discover -s integration_tests -t .
"""

import copy
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from credit_scoring import cli, service

SAMPLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "data", "sample_applicants.json")


def load_sample():
    with open(SAMPLE, encoding="utf-8") as handle:
        return {r["applicant_id"]: r for r in json.load(handle)}


def scripted(answers):
    feed = iter(answers)
    return lambda prompt: next(feed)


class TestServiceFixes(unittest.TestCase):
    """Decision rules in service.assess_application."""

    def setUp(self):
        self.registry = load_sample()

    def assess(self, applicant_id, amount, term, **changes):
        record = copy.deepcopy(self.registry[applicant_id])
        record.update(changes.pop("record", {}))
        record["financial_profile"].update(changes)
        return service.assess_application(record, record["financial_profile"],
                                          {"amount": amount, "term_months": term})

    def test_amount_above_maximum_is_referred_not_approved(self):
        # Maximum loan for SHAPR-0001 is 28,200; 30,000 was approved before the fix
        result = self.assess("SHAPR-0001", 30000, 60)
        self.assertEqual(result["max_loan_amount"], 28200)
        self.assertEqual(result["decision"], "REFER")
        self.assertIn("AMOUNT_ABOVE_MAXIMUM", result["referral_reasons"])

    def test_amount_within_maximum_is_still_approved(self):
        result = self.assess("SHAPR-0001", 20000, 60)
        self.assertEqual(result["decision"], "APPROVE")
        self.assertEqual(result["referral_reasons"], [])

    def test_income_flagged_verify_is_referred(self):
        result = self.assess("SHAPR-0001", 10000, 48, employment_status="SELF_EMPLOYED",
                             employment_type="SELF_EMPLOYED", annual_income=160000,
                             months_in_role=60)
        self.assertEqual(result["income_check"], "VERIFY")
        self.assertEqual(result["decision"], "REFER")
        self.assertIn("INCOME_NEEDS_VERIFICATION", result["referral_reasons"])

    def test_age_is_checked_against_the_requested_term(self):
        # 74 + 7 years (84 months) = 81 at the end of the loan, over the limit of 75
        with self.assertRaises(ValueError):
            self.assess("SHAPR-0001", 10000, 84, record={"age": 74})
        # a 12-month loan ends at 75, which is allowed
        self.assertIn(self.assess("SHAPR-0001", 10000, 12, record={"age": 74})["decision"],
                      ("APPROVE", "REFER", "DECLINE"))

    def test_loan_limits_apply_to_every_risk_band(self):
        # VERY_POOR applicants used to skip the amount and term checks
        with self.assertRaises(ValueError):
            self.assess("KHAAI-0003", 500, 24, missed_payments=10, defaults_count=5)
        with self.assertRaises(ValueError):
            self.assess("KHAAI-0003", 5000, 120, missed_payments=10, defaults_count=5)

    def test_bankruptcy_decline_gives_a_specific_reason(self):
        result = self.assess("KHAAI-0003", 5000, 24, is_bankrupt=True, is_discharged=False,
                             years_since_discharge=0)
        self.assertEqual(result["decision"], "DECLINE")
        self.assertIn("UNDISCHARGED_BANKRUPTCY", result["decline_reasons"])
        self.assertNotIn("POLICY_RULES", result["decline_reasons"])

    def test_student_without_contract_can_be_assessed(self):
        result = self.assess("LIXTO-0004", 2000, 24, employment_status="STUDENT",
                             employment_type="NONE", months_in_role=0, annual_income=8000)
        self.assertIn(result["decision"], ("APPROVE", "REFER", "DECLINE"))


    def test_referred_applicant_is_told_why(self):
        record = self.registry["WALJA-0002"]
        result = service.assess_application(record, record["financial_profile"],
                                            {"amount": 6000, "term_months": 36})
        self.assertEqual(result["decision"], "REFER")
        self.assertIn("SCORE_BELOW_AUTO_APPROVAL", result["referral_reasons"])
        self.assertIn("AMOUNT_ABOVE_MAXIMUM", result["referral_reasons"])


class TestMenuFixes(unittest.TestCase):
    """Behaviour of the text menu in cli.py."""

    def setUp(self):
        self.registry = load_sample()

    def profile_answers(self, status="EMPLOYED"):
        answers = ["40000", status]
        if status not in ("UNEMPLOYED", "STUDENT"):
            answers += ["permanent", "30"]
        return answers + ["24", "0", "0", "500", "5000", "60", "40", "1", "12", "0", "0",
                          "n", "n", "n", "0", "1", "0", "0", "700", "150", "2000", "0"]

    def new_applicant(self):
        record = copy.deepcopy(self.registry["WALJA-0002"])
        record.pop("financial_profile")
        self.registry["NEW-0001"] = record
        return record

    def test_unsecured_debt_is_asked(self):
        profile = cli.ask_profile(scripted(self.profile_answers()))
        self.assertEqual(profile["existing_unsecured_debt"], 2000)

    def test_lower_case_codes_are_accepted(self):
        profile = cli.ask_profile(scripted(self.profile_answers("employed")))
        self.assertEqual(profile["employment_status"], "EMPLOYED")
        self.assertEqual(profile["employment_type"], "PERMANENT")

    def test_contract_questions_skipped_for_students(self):
        profile = cli.ask_profile(scripted(self.profile_answers("STUDENT")))
        self.assertEqual(profile["employment_type"], "NONE")
        self.assertEqual(profile["months_in_role"], 0)

    def test_failed_assessment_does_not_lock_the_profile(self):
        record = self.new_applicant()
        bad = ["NEW-0001"] + self.profile_answers("EMPLOYD") + ["5000", "36"]
        with self.assertRaises(ValueError):
            cli.assess(self.registry, scripted(bad))
        self.assertNotIn("financial_profile", record)
        good = ["NEW-0001"] + self.profile_answers() + ["5000", "36"]
        with redirect_stdout(io.StringIO()):
            cli.assess(self.registry, scripted(good))
        self.assertIn("financial_profile", record)

    def test_declined_applicant_is_not_offered_a_maximum_loan(self):
        out = io.StringIO()
        with redirect_stdout(out):
            result = cli.assess(self.registry, scripted(["KHAAI-0003", "15000", "60"]))
        self.assertEqual(result["decision"], "DECLINE")
        self.assertNotIn("Maximum loan available", out.getvalue())

    def test_override_is_recorded_with_reason_and_level(self):
        with redirect_stdout(io.StringIO()):
            cli.assess(self.registry, scripted(["WALJA-0002", "6000", "36"]))
            cli.override(self.registry, scripted(["WALJA-0002", "APPROVE", "2",
                                                   "Payslips verified by underwriter"]))
        last = self.registry["WALJA-0002"]["last_assessment"]
        self.assertEqual(last["decision"], "APPROVE")
        self.assertEqual(last["override"]["from"], "REFER")
        self.assertEqual(last["override"]["level"], 2)
        self.assertEqual(last["override"]["reason"], "Payslips verified by underwriter")

    def test_two_level_2_overrides_cannot_approve_a_decline(self):
        with redirect_stdout(io.StringIO()):
            cli.assess(self.registry, scripted(["KHAAI-0003", "15000", "60"]))
            cli.override(self.registry, scripted(["KHAAI-0003", "REFER", "2",
                                                   "Refer for a manual review"]))
            with self.assertRaises(PermissionError):
                cli.override(self.registry, scripted(["KHAAI-0003", "APPROVE", "2",
                                                       "Approve after the manual review"]))
        self.assertEqual(self.registry["KHAAI-0003"]["last_assessment"]["decision"], "REFER")

    def test_corrupted_data_file_does_not_crash_the_menu(self):
        folder = tempfile.mkdtemp(prefix="cst_bad_")
        path = os.path.join(folder, "applicants.json")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("{ this is not json")
        with redirect_stdout(io.StringIO()):
            registry = cli.run(path, input_func=scripted(["7"]))
        self.assertEqual(registry, {})
        with open(path + ".corrupted", encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "{ this is not json")

    def registration_answers(self, status="RENTING", years="3"):
        return ["Ada", "Lovelace", "ada@example.com", "30", "LE1 7RH", "3", status, years]

    def test_register_rejects_unknown_residential_status(self):
        with self.assertRaises(ValueError):
            cli.register(self.registry, scripted(self.registration_answers(status="CASTLE")))
        self.assertFalse(any(r.get("email") == "ada@example.com" for r in self.registry.values()))

    def test_register_rejects_negative_years_at_address(self):
        with self.assertRaises(ValueError):
            cli.register(self.registry, scripted(self.registration_answers(years="-3")))

    def test_register_still_accepts_a_valid_applicant(self):
        with redirect_stdout(io.StringIO()):
            new_id = cli.register(self.registry, scripted(self.registration_answers()))
        self.assertEqual(self.registry[new_id]["residential_status"], "RENTING")

    def test_update_rejects_an_email_used_by_another_applicant(self):
        taken = self.registry["SHAPR-0001"]["email"]
        with self.assertRaises(ValueError):
            cli.update(self.registry, scripted(["WALJA-0002", "email", taken.upper()]))
        self.assertNotEqual(self.registry["WALJA-0002"]["email"], taken)


if __name__ == "__main__":
    unittest.main()
