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


# US-13 boundaries: oldest 6, 24, 60, 120; average 12; average = oldest
@cases(score_credit_history_length, [
    ("oldest_5", (5, 5), 0),
    ("oldest_6", (6, 6), 10),
    ("oldest_23", (23, 12), 25),
    ("oldest_24", (24, 12), 50),
    ("oldest_59", (59, 12), 50),
    ("oldest_60", (60, 12), 75),
    ("oldest_119", (119, 12), 75),
    ("oldest_120", (120, 12), 100),
    ("average_11", (120, 11), 85),
    ("average_12", (120, 12), 100),
    ("average_equals_oldest", (50, 50), 50),
    ("average_one_above_oldest", (50, 51), ValueError),
    ("average_minus_1", (50, -1), ValueError),
])
class TestScoreCreditHistoryLength(unittest.TestCase):
    pass


# US-14 boundaries: searches 0/1/5/6, months 2/3
@cases(calculate_enquiry_penalty, [
    ("searches_minus_1", (-1, 0), ValueError),
    ("searches_0", (0, 0), 0),
    ("searches_1", (1, 0), 10),
    ("searches_5", (5, 0), 50),
    ("searches_6", (6, 0), 50),
    ("months_minus_1", (1, -1), ValueError),
    ("months_2", (4, 2), 40),
    ("months_3", (4, 3), 20),
    ("months_3_odd_penalty", (1, 3), 5),
])
class TestEnquiryPenalty(unittest.TestCase):
    pass


# US-15 boundaries: defaults 0/1/2/3, months 11/12 and 71/72
@cases(assess_default_record, [
    ("defaults_0_no_ccj", (0, 50, False), "CLEAN"),
    ("defaults_1", (1, 50, False), "HISTORIC"),
    ("defaults_2", (2, 50, False), "HISTORIC"),
    ("defaults_3", (3, 50, False), "RECENT"),
    ("months_11", (1, 11, False), "RECENT"),
    ("months_12", (1, 12, False), "HISTORIC"),
    ("ccj_months_71", (0, 71, True), "SEVERE"),
    ("ccj_months_72", (0, 72, True), "HISTORIC"),
    ("months_minus_1", (0, -1, True), ValueError),
])
class TestAssessDefaultRecord(unittest.TestCase):
    pass


# US-16 boundaries: years 0/-1 and 5/6
@cases(check_bankruptcy_status, [
    ("years_minus_1", (True, True, -1), ValueError),
    ("years_0", (True, True, 0), "HIGH_RISK"),
    ("years_5", (True, True, 5), "HIGH_RISK"),
    ("years_5_9", (True, True, 5.9), "HIGH_RISK"),
    ("years_6", (True, True, 6), "CLEAR"),
    ("years_7", (True, True, 7), "CLEAR"),
])
class TestCheckBankruptcyStatus(unittest.TestCase):
    pass


# US-17 boundaries: each count at -1 / 0 / 1
@cases(calculate_account_mix_score, [
    ("cards_minus_1", (-1, 0, 0), ValueError),
    ("all_0", (0, 0, 0), 0),
    ("cards_1", (1, 0, 0), 50),
    ("loans_1", (0, 1, 0), 50),
    ("mortgages_1", (0, 0, 1), 50),
    ("mortgages_minus_1", (1, 1, -1), ValueError),
])
class TestAccountMixScore(unittest.TestCase):
    pass


# US-18 boundaries: factors 0/100 and -1/101, SEVERE cap at 20, floor at 0
@cases(calculate_credit_history_score, [
    ("all_factors_0", (0, 0, 0, 0, "CLEAN"), 0),
    ("all_factors_100", (100, 100, 100, 0, "CLEAN"), 100.0),
    ("factor_101", (100, 100, 101, 0, "CLEAN"), ValueError),
    ("factor_minus_1", (-1, 100, 100, 0, "CLEAN"), ValueError),
    ("penalty_0", (50, 50, 50, 0, "CLEAN"), 50.0),
    ("penalty_minus_1", (50, 50, 50, -1, "CLEAN"), ValueError),
    ("severe_score_exactly_20", (20, 20, 20, 0, "SEVERE"), 20),
    ("severe_score_just_above_20", (21, 21, 21, 0, "SEVERE"), 20),
    ("severe_score_just_below_20", (19, 19, 19, 0, "SEVERE"), 19.0),
    ("recent_lands_on_0", (25, 25, 25, 0, "RECENT"), 0),
    ("recent_just_above_0", (26, 26, 26, 0, "RECENT"), 1.0),
])
class TestCreditHistoryScore(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
