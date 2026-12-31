"""White-box testing - Statement Testing (statement coverage, Lab 10).
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Technique: the smallest set of inputs that executes every statement at
least once (100% statement coverage). The statements each case reaches are
listed next to it. Measured with coverage.py (see run_tests.py).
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


# US-10: S1 raise | S2 total + return 50 | S3 score + return 0 | S4 return rounded score
@cases(calculate_payment_history_score, [
    ("s1_raise", (-1, 0, 0), ValueError),
    ("s2_thin_file", (0, 0, 0), 50),
    ("s3_floor", (0, 0, 2), 0),
    ("s4_score", (9, 1, 0), 85.0),
])
class TestPaymentHistoryScore(unittest.TestCase):
    pass


# US-11: S1 raise negative | S2 raise balance on zero limit | S3 return 0.0 | S4 return ratio
@cases(calculate_credit_utilisation, [
    ("s1_negative", (-1, 1), ValueError),
    ("s2_zero_limit_balance", (5, 0), ValueError),
    ("s3_zero_zero", (0, 0), 0.0),
    ("s4_ratio", (1, 4), 0.25),
])
class TestCreditUtilisation(unittest.TestCase):
    pass


# US-12: one statement per band - 7 cases
@cases(score_credit_utilisation, [
    ("s1_raise", (-0.5,), ValueError),
    ("s2_100", (0.1,), 100),
    ("s3_80", (0.3,), 80),
    ("s4_60", (0.5,), 60),
    ("s5_30", (0.75,), 30),
    ("s6_10", (1.0,), 10),
    ("s7_0", (5.0,), 0),
])
class TestScoreCreditUtilisation(unittest.TestCase):
    pass


# US-13: S1 raise negative | S2 raise average | S3 return 0 | S4 points=100 | S5 points=75
#        S6 points=50 | S7 points=25 + minus 15 + return
@cases(score_credit_history_length, [
    ("s1_negative", (-1, -1), ValueError),
    ("s2_average_too_big", (6, 7), ValueError),
    ("s3_too_new", (0, 0), 0),
    ("s4_100", (120, 60), 100),
    ("s5_75", (60, 60), 75),
    ("s6_50", (24, 24), 50),
    ("s7_25_minus_15", (6, 0), 10),
])
class TestScoreCreditHistoryLength(unittest.TestCase):
    pass


# US-14: S1 raise | S2 return 0 | S3 penalty=10*n | S4 penalty=50 + halve + return
@cases(calculate_enquiry_penalty, [
    ("s1_raise", (0, -1), ValueError),
    ("s2_zero", (0, 0), 0),
    ("s3_per_search", (2, 0), 20),
    ("s4_cap_and_halve", (7, 3), 25),
])
class TestEnquiryPenalty(unittest.TestCase):
    pass


# US-15: S1 raise | S2 CLEAN | S3 SEVERE | S4 RECENT | S5 HISTORIC
@cases(assess_default_record, [
    ("s1_raise", (-1, 1, False), ValueError),
    ("s2_clean", (0, 1, False), "CLEAN"),
    ("s3_severe", (1, 1, True), "SEVERE"),
    ("s4_recent", (1, 1, False), "RECENT"),
    ("s5_historic", (1, 20, False), "HISTORIC"),
])
class TestAssessDefaultRecord(unittest.TestCase):
    pass


# US-16: S1 raise years | S2 raise discharge | S3 CLEAR | S4 BLOCK | S5 HIGH_RISK | S6 CLEAR
@cases(check_bankruptcy_status, [
    ("s1_years", (False, False, -1), ValueError),
    ("s2_discharge", (False, True, 0), ValueError),
    ("s3_not_bankrupt", (False, False, 0), "CLEAR"),
    ("s4_block", (True, False, 0), "BLOCK"),
    ("s5_high_risk", (True, True, 1), "HIGH_RISK"),
    ("s6_aged_off", (True, True, 6), "CLEAR"),
])
class TestCheckBankruptcyStatus(unittest.TestCase):
    pass


# US-17: S1 raise | S2-S4 all three increments + return
@cases(calculate_account_mix_score, [
    ("s1_raise", (-1, 0, 0), ValueError),
    ("s2_s4_all_types", (1, 1, 1), 100),
])
class TestAccountMixScore(unittest.TestCase):
    pass


# US-18: S1 raise factor | S2 raise penalty | S3 cap 20 | S4 minus 25 | S5 minus 10
#        S6 raise category | S7 floor 0 + return
@cases(calculate_credit_history_score, [
    ("s1_factor", (0, 0, 200, 0, "CLEAN"), ValueError),
    ("s2_penalty", (0, 0, 0, -1, "CLEAN"), ValueError),
    ("s3_cap", (100, 100, 100, 0, "SEVERE"), 20),
    ("s4_recent", (100, 100, 100, 0, "RECENT"), 75.0),
    ("s5_historic", (100, 100, 100, 0, "HISTORIC"), 90.0),
    ("s6_unknown", (100, 100, 100, 0, "NONE"), ValueError),
    ("s7_floor", (0, 0, 0, 0, "RECENT"), 0),
])
class TestCreditHistoryScore(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
