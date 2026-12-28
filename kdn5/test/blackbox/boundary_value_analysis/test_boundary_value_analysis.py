"""Black-box testing - Boundary Value Analysis (BVA).
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Technique: for every boundary in the specification we test just below, on
and just above it. Tool: Python unittest (run with coverage.py).
"""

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
from test_support.cases import cases


# US-10 boundaries: counts at 0/-1, total 0/1, score floor at 0
@cases(calculate_payment_history_score, [
    ("on_time_minus_1", (-1, 0, 0), ValueError),
    ("total_0", (0, 0, 0), 50),
    ("total_1_on_time", (1, 0, 0), 100.0),
    ("total_1_late", (0, 1, 0), 0),
    ("total_1_missed", (0, 0, 1), 0),
    ("score_just_above_0", (19, 0, 5), 4.2),
    ("score_exactly_0", (1, 4, 0), 0),
    ("score_just_below_0", (1, 5, 0), 0),
])
class TestPaymentHistoryScore(unittest.TestCase):
    pass


# US-11 boundaries: limit 0/1, balance 0/-1, ratio 1.0
@cases(calculate_credit_utilisation, [
    ("balance_minus_1", (-1, 1000), ValueError),
    ("limit_minus_1", (0, -1), ValueError),
    ("limit_0_balance_0", (0, 0), 0.0),
    ("limit_0_balance_1", (1, 0), ValueError),
    ("limit_1_balance_0", (0, 1), 0.0),
    ("ratio_just_below_1", (999, 1000), 0.999),
    ("ratio_1", (1000, 1000), 1.0),
    ("ratio_just_above_1", (1001, 1000), 1.001),
])
class TestCreditUtilisation(unittest.TestCase):
    pass


# US-12 boundaries: 0, 0.10, 0.30, 0.50, 0.75, 1.00 (band edges are inclusive)
@cases(score_credit_utilisation, [
    ("minus_0_01", (-0.01,), ValueError),
    ("u_0", (0.0,), 100),
    ("u_0_10", (0.10,), 100),
    ("u_0_11", (0.11,), 80),
    ("u_0_30", (0.30,), 80),
    ("u_0_31", (0.31,), 60),
    ("u_0_50", (0.50,), 60),
    ("u_0_51", (0.51,), 30),
    ("u_0_75", (0.75,), 30),
    ("u_0_76", (0.76,), 10),
    ("u_1_00", (1.00,), 10),
    ("u_1_01", (1.01,), 0),
])
class TestScoreCreditUtilisation(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
