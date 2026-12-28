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


if __name__ == "__main__":
    unittest.main()
