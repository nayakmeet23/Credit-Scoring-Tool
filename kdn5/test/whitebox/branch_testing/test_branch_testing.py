"""White-box testing - Branch Testing (branch / decision coverage, Lab 10).
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Technique: every decision takes both its True and False outcome at least
once. Decisions are numbered D1, D2, ... in source order and each case
lists the outcomes it covers. Measured with coverage.py --branch.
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


# US-10: D1 negative | D2 total == 0 | D3 score < 0
@cases(calculate_payment_history_score, [
    ("d1T", (0, -1, 0), ValueError),
    ("d1F_d2T", (0, 0, 0), 50),
    ("d2F_d3T", (1, 0, 3), 0),
    ("d2F_d3F", (3, 1, 0), 70.0),
])
class TestPaymentHistoryScore(unittest.TestCase):
    pass


# US-11: D1 negative | D2 limit == 0 | D3 balance > 0
@cases(calculate_credit_utilisation, [
    ("d1T", (0, -5), ValueError),
    ("d2T_d3T", (10, 0), ValueError),
    ("d2T_d3F", (0, 0), 0.0),
    ("d2F", (300, 1200), 0.25),
])
class TestCreditUtilisation(unittest.TestCase):
    pass


# US-12: D1..D6 one decision per band
@cases(score_credit_utilisation, [
    ("d1T", (-1.0,), ValueError),
    ("d2T", (0.01,), 100),
    ("d2F_d3T", (0.2,), 80),
    ("d3F_d4T", (0.4,), 60),
    ("d4F_d5T", (0.6,), 30),
    ("d5F_d6T", (0.8,), 10),
    ("d6F", (1.2,), 0),
])
class TestScoreCreditUtilisation(unittest.TestCase):
    pass


# US-13: D1 negative | D2 average > oldest | D3 < 6 | D4 >= 120 | D5 >= 60 | D6 >= 24 | D7 avg < 12
@cases(score_credit_history_length, [
    ("d1T", (0, -1), ValueError),
    ("d1F_d2T", (10, 11), ValueError),
    ("d2F_d3T", (5, 5), 0),
    ("d4T_d7F", (150, 100), 100),
    ("d4F_d5T_d7T", (80, 6), 60),
    ("d5F_d6T_d7F", (36, 20), 50),
    ("d6F_d7T", (8, 4), 10),
])
class TestScoreCreditHistoryLength(unittest.TestCase):
    pass


# US-14: D1 negative | D2 no searches | D3 <= 5 | D4 months >= 3
@cases(calculate_enquiry_penalty, [
    ("d1T", (-3, 0), ValueError),
    ("d1F_d2T", (0, 2), 0),
    ("d3T_d4F", (4, 2), 40),
    ("d3F_d4T", (6, 3), 25),
])
class TestEnquiryPenalty(unittest.TestCase):
    pass


# US-15: D1 negative | D2 clean | D3 recent CCJ | D4 3+ defaults or recent
@cases(assess_default_record, [
    ("d1T", (0, -2, True), ValueError),
    ("d1F_d2T", (0, 2, False), "CLEAN"),
    ("d2F_d3T", (0, 2, True), "SEVERE"),
    ("d3F_d4T", (5, 50, False), "RECENT"),
    ("d3F_d4F", (1, 50, False), "HISTORIC"),
])
class TestAssessDefaultRecord(unittest.TestCase):
    pass


# US-16: D1 years < 0 | D2 discharged without bankruptcy | D3 not bankrupt
#        D4 not discharged | D5 years < 6
@cases(check_bankruptcy_status, [
    ("d1T", (True, True, -3), ValueError),
    ("d1F_d2T", (False, True, 1), ValueError),
    ("d2F_d3T", (False, False, 1), "CLEAR"),
    ("d3F_d4T", (True, False, 1), "BLOCK"),
    ("d4F_d5T", (True, True, 1), "HIGH_RISK"),
    ("d4F_d5F", (True, True, 9), "CLEAR"),
])
class TestCheckBankruptcyStatus(unittest.TestCase):
    pass


# US-17: D1 negative | D2 cards > 0 | D3 loans > 0 | D4 mortgages > 0
@cases(calculate_account_mix_score, [
    ("d1T", (0, 0, -2), ValueError),
    ("d2T_d3T_d4T", (2, 2, 2), 100),
    ("d2F_d3F_d4F", (0, 0, 0), 0),
])
class TestAccountMixScore(unittest.TestCase):
    pass


# US-18: D1 factor out of range (loop) | D2 penalty < 0 | D3 SEVERE | D3a > 20 | D4 RECENT
#        D5 HISTORIC | D6 not CLEAN | D7 score < 0
@cases(calculate_credit_history_score, [
    ("d1T", (-1, 50, 50, 0, "CLEAN"), ValueError),
    ("d1F_d2T", (50, 50, 50, -2, "CLEAN"), ValueError),
    ("d3T_d3aT", (60, 60, 60, 0, "SEVERE"), 20),
    ("d3T_d3aF", (10, 10, 10, 0, "SEVERE"), 10.0),
    ("d3F_d4T_d7T", (10, 10, 10, 0, "RECENT"), 0),
    ("d4F_d5T_d7F", (60, 60, 60, 0, "HISTORIC"), 50.0),
    ("d5F_d6T", (60, 60, 60, 0, "UNKNOWN"), ValueError),
    ("d6F", (60, 60, 60, 0, "CLEAN"), 60.0),
])
class TestCreditHistoryScore(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
