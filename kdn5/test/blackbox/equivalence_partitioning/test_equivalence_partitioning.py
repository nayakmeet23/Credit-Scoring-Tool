"""Black-box testing - Equivalence Partitioning (EP).
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Technique: the input domain of each function is split into equivalence
classes (ECs) that the specification treats the same way. One
representative value is tested per class, for valid (V) and invalid (I)
classes. Tool: Python unittest (run with coverage.py for coverage).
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


# US-10 calculate_payment_history_score(on_time, late, missed)
# EC1 all on time | EC2 mixed record, score > 0 | EC3 mixed, score floors at 0
# EC4 no history (thin file) | EC5 a negative count (I)
@cases(calculate_payment_history_score, [
    ("ec1_all_on_time", (24, 0, 0), 100.0),
    ("ec2_mixed_positive", (20, 2, 2), 43.3),
    ("ec3_floored_at_zero", (2, 5, 5), 0),
    ("ec4_no_history", (0, 0, 0), 50),
    ("ec5_negative_on_time", (-1, 0, 0), ValueError),
    ("ec5_negative_late", (5, -1, 0), ValueError),
    ("ec5_negative_missed", (5, 0, -1), ValueError),
])
class TestPaymentHistoryScore(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
