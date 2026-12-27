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


if __name__ == "__main__":
    unittest.main()
