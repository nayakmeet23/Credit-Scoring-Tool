"""Black-box testing - Random-Based Testing.
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Technique: inputs are drawn at random from the whole domain (valid and
invalid). Each test uses an ORACLE - an independent re-statement of the
specification or properties that must always hold. The fixed seed makes
failures reproducible. Tool: Python unittest + the standard random module.
The tests Pynguin generated with its RANDOM algorithm (Lab 9) are in
test_pynguin_random.py in this package.
"""

import random
import unittest

from credit_scoring.credit_history import CreditHistoryScorer
assess_default_record = CreditHistoryScorer.assess_default_record
calculate_account_mix_score = CreditHistoryScorer.calculate_account_mix_score
calculate_credit_history_score = CreditHistoryScorer.calculate_credit_history_score
calculate_credit_utilisation = CreditHistoryScorer.calculate_credit_utilisation
calculate_enquiry_penalty = CreditHistoryScorer.calculate_enquiry_penalty
calculate_payment_history_score = CreditHistoryScorer.calculate_payment_history_score
check_bankruptcy_status = CreditHistoryScorer.check_bankruptcy_status
score_credit_history_length = CreditHistoryScorer.score_credit_history_length
score_credit_utilisation = CreditHistoryScorer.score_credit_utilisation

SEED = 7095
RUNS = 500


class TestPaymentHistoryScore(unittest.TestCase):
    """US-10: oracle = range 0-100 and more missed payments never raise the score."""

    def test_random_payment_records(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            on_time, late, missed = rng.randint(-2, 40), rng.randint(-2, 10), rng.randint(-2, 10)
            if min(on_time, late, missed) < 0:
                with self.assertRaises(ValueError):
                    calculate_payment_history_score(on_time, late, missed)
                continue
            score = calculate_payment_history_score(on_time, late, missed)
            self.assertTrue(0 <= score <= 100, score)
            if on_time + late + missed > 0:
                worse = calculate_payment_history_score(on_time, late, missed + 1)
                self.assertLessEqual(worse, score)


class TestCreditUtilisation(unittest.TestCase):
    """US-11: oracle = ratio * limit gives back the balance."""

    def test_random_balances(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            balance, limit = rng.randint(-100, 20000), rng.choice([0, rng.randint(-100, 20000)])
            if balance < 0 or limit < 0 or (limit == 0 and balance > 0):
                with self.assertRaises(ValueError):
                    calculate_credit_utilisation(balance, limit)
                continue
            ratio = calculate_credit_utilisation(balance, limit)
            self.assertGreaterEqual(ratio, 0)
            if limit:
                self.assertAlmostEqual(ratio * limit, balance, delta=limit * 0.0001)


class TestScoreCreditUtilisation(unittest.TestCase):
    """US-12: oracle = band table + higher utilisation never scores higher."""

    def test_random_ratios(self):
        rng = random.Random(SEED)
        bands = [(0.10, 100), (0.30, 80), (0.50, 60), (0.75, 30), (1.00, 10)]
        for _ in range(RUNS):
            ratio = round(rng.uniform(-0.5, 1.5), 3)
            if ratio < 0:
                with self.assertRaises(ValueError):
                    score_credit_utilisation(ratio)
                continue
            expected = next((points for limit, points in bands if ratio <= limit), 0)
            self.assertEqual(score_credit_utilisation(ratio), expected, ratio)
            self.assertGreaterEqual(score_credit_utilisation(ratio),
                                    score_credit_utilisation(ratio + 0.05))


class TestScoreCreditHistoryLength(unittest.TestCase):
    """US-13: oracle = independent table + longer history never scores lower."""

    def test_random_histories(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            oldest, average = rng.randint(-5, 300), rng.randint(-5, 300)
            if oldest < 0 or average < 0 or average > oldest:
                with self.assertRaises(ValueError):
                    score_credit_history_length(oldest, average)
                continue
            if oldest < 6:
                expected = 0
            else:
                expected = [p for limit, p in [(120, 100), (60, 75), (24, 50), (0, 25)]
                            if oldest >= limit][0] - (15 if average < 12 else 0)
            self.assertEqual(score_credit_history_length(oldest, average), expected)
            self.assertLessEqual(score_credit_history_length(oldest, average),
                                 score_credit_history_length(oldest + 12, average))


class TestEnquiryPenalty(unittest.TestCase):
    """US-14: oracle = 0 <= penalty <= 50 and an older search never costs more."""

    def test_random_searches(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            searches, months = rng.randint(-2, 15), rng.randint(-2, 12)
            if searches < 0 or months < 0:
                with self.assertRaises(ValueError):
                    calculate_enquiry_penalty(searches, months)
                continue
            penalty = calculate_enquiry_penalty(searches, months)
            self.assertTrue(0 <= penalty <= 50)
            self.assertEqual(penalty == 0, searches == 0)
            self.assertLessEqual(calculate_enquiry_penalty(searches, months + 3), penalty)


class TestAssessDefaultRecord(unittest.TestCase):
    """US-15: oracle = independent decision table."""

    def test_random_records(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            defaults, months, ccj = rng.randint(-1, 6), rng.randint(-1, 120), rng.random() < 0.4
            if defaults < 0 or months < 0:
                with self.assertRaises(ValueError):
                    assess_default_record(defaults, months, ccj)
                continue
            if defaults == 0 and not ccj:
                expected = "CLEAN"
            elif ccj and months < 72:
                expected = "SEVERE"
            elif defaults >= 3 or months < 12:
                expected = "RECENT"
            else:
                expected = "HISTORIC"
            self.assertEqual(assess_default_record(defaults, months, ccj), expected)


class TestCheckBankruptcyStatus(unittest.TestCase):
    """US-16: oracle = BLOCK only for undischarged bankrupts, result in the allowed set."""

    def test_random_bankruptcy_records(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            bankrupt, discharged = rng.random() < 0.5, rng.random() < 0.5
            years = rng.randint(-2, 12)
            if years < 0 or (discharged and not bankrupt):
                with self.assertRaises(ValueError):
                    check_bankruptcy_status(bankrupt, discharged, years)
                continue
            status = check_bankruptcy_status(bankrupt, discharged, years)
            self.assertIn(status, ("CLEAR", "BLOCK", "HIGH_RISK"))
            self.assertEqual(status == "BLOCK", bankrupt and not discharged)
            self.assertEqual(status == "HIGH_RISK", bankrupt and discharged and years < 6)


class TestAccountMixScore(unittest.TestCase):
    """US-17: oracle = score depends only on how many types are held."""

    def test_random_accounts(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            counts = [rng.randint(-1, 4) for _ in range(3)]
            if min(counts) < 0:
                with self.assertRaises(ValueError):
                    calculate_account_mix_score(*counts)
                continue
            held = sum(1 for count in counts if count > 0)
            self.assertEqual(calculate_account_mix_score(*counts), [0, 50, 80, 100][held])


class TestCreditHistoryScore(unittest.TestCase):
    """US-18: oracle = range 0-100, adverse categories never score higher than CLEAN."""

    def test_random_factor_combinations(self):
        rng = random.Random(SEED)
        categories = ["CLEAN", "HISTORIC", "RECENT", "SEVERE"]
        for _ in range(RUNS):
            factors = [rng.randint(-10, 110) for _ in range(3)]
            penalty = rng.randint(-5, 50)
            category = rng.choice(categories + ["OTHER"])
            invalid = (any(f < 0 or f > 100 for f in factors) or penalty < 0
                       or category == "OTHER")
            if invalid:
                with self.assertRaises(ValueError):
                    calculate_credit_history_score(*factors, penalty, category)
                continue
            score = calculate_credit_history_score(*factors, penalty, category)
            clean = calculate_credit_history_score(*factors, penalty, "CLEAN")
            self.assertTrue(0 <= score <= 100)
            self.assertLessEqual(score, clean)
            if category == "SEVERE":
                self.assertLessEqual(score, 20)


if __name__ == "__main__":
    unittest.main()
