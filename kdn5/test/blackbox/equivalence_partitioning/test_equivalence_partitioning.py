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


# US-11 calculate_credit_utilisation(balance, limit)
# EC1 normal (0 < balance <= limit) | EC2 over the limit | EC3 no credit (0, 0)
# EC4 balance on zero limit (I) | EC5 negative balance (I) | EC6 negative limit (I)
@cases(calculate_credit_utilisation, [
    ("ec1_normal", (500, 5000), 0.1),
    ("ec2_over_limit", (6000, 5000), 1.2),
    ("ec3_no_credit", (0, 0), 0.0),
    ("ec4_balance_on_zero_limit", (100, 0), ValueError),
    ("ec5_negative_balance", (-1, 100), ValueError),
    ("ec6_negative_limit", (100, -1), ValueError),
])
class TestCreditUtilisation(unittest.TestCase):
    pass


# US-12 score_credit_utilisation(utilisation)
# EC1 0-10% | EC2 10-30% | EC3 30-50% | EC4 50-75% | EC5 75-100% | EC6 over 100%
# EC7 negative (I)
@cases(score_credit_utilisation, [
    ("ec1_very_low", (0.05,), 100),
    ("ec2_low", (0.2,), 80),
    ("ec3_moderate", (0.4,), 60),
    ("ec4_high", (0.6,), 30),
    ("ec5_very_high", (0.9,), 10),
    ("ec6_over_limit", (1.3,), 0),
    ("ec7_negative", (-0.1,), ValueError),
])
class TestScoreCreditUtilisation(unittest.TestCase):
    pass


# US-13 score_credit_history_length(oldest, average)
# oldest: EC1 < 6 | EC2 6-24 | EC3 24-60 | EC4 60-120 | EC5 >= 120
# average: EC6 < 12 | EC7 >= 12 | invalid: EC8 negative | EC9 average > oldest
@cases(score_credit_history_length, [
    ("ec1_too_new", (5, 2), 0),
    ("ec2_ec7_short", (12, 12), 25),
    ("ec3_ec7_medium", (30, 20), 50),
    ("ec4_ec7_long", (70, 30), 75),
    ("ec5_ec7_very_long", (130, 70), 100),
    ("ec5_ec6_young_average", (130, 10), 85),
    ("ec8_negative", (-1, 0), ValueError),
    ("ec9_average_above_oldest", (10, 20), ValueError),
])
class TestScoreCreditHistoryLength(unittest.TestCase):
    pass


# US-14 calculate_enquiry_penalty(hard_searches, months_since_last)
# searches: EC1 none | EC2 1-5 | EC3 more than 5 | EC4 negative (I)
# months:   EC5 under 3 | EC6 3 or more | EC7 negative (I)
@cases(calculate_enquiry_penalty, [
    ("ec1_no_searches", (0, 1), 0),
    ("ec2_ec5_some_recent", (3, 1), 30),
    ("ec2_ec6_some_older", (3, 4), 15),
    ("ec3_ec5_many_recent", (8, 0), 50),
    ("ec3_ec6_many_older", (8, 5), 25),
    ("ec4_negative_searches", (-2, 1), ValueError),
    ("ec7_negative_months", (2, -1), ValueError),
])
class TestEnquiryPenalty(unittest.TestCase):
    pass


# US-15 assess_default_record(defaults, months_since_last, has_ccj)
# EC1 clean | EC2 recent CCJ (SEVERE) | EC3 3+ defaults | EC4 last event < 12 months
# EC5 old isolated events (HISTORIC) | EC6 old CCJ (HISTORIC) | EC7 negative input (I)
@cases(assess_default_record, [
    ("ec1_clean", (0, 0, False), "CLEAN"),
    ("ec2_recent_ccj", (0, 30, True), "SEVERE"),
    ("ec3_many_defaults", (3, 40, False), "RECENT"),
    ("ec4_recent_default", (1, 6, False), "RECENT"),
    ("ec5_old_default", (1, 40, False), "HISTORIC"),
    ("ec6_old_ccj", (2, 80, True), "HISTORIC"),
    ("ec7_negative_defaults", (-1, 0, False), ValueError),
    ("ec7_negative_months", (1, -1, False), ValueError),
])
class TestAssessDefaultRecord(unittest.TestCase):
    pass


# US-16 check_bankruptcy_status(is_bankrupt, is_discharged, years)
# EC1 never bankrupt | EC2 undischarged | EC3 discharged < 6 years
# EC4 discharged >= 6 years | EC5 discharged but never bankrupt (I) | EC6 negative years (I)
@cases(check_bankruptcy_status, [
    ("ec1_never_bankrupt", (False, False, 0), "CLEAR"),
    ("ec2_undischarged", (True, False, 0), "BLOCK"),
    ("ec3_recently_discharged", (True, True, 2), "HIGH_RISK"),
    ("ec4_discharged_long_ago", (True, True, 8), "CLEAR"),
    ("ec5_discharge_without_bankruptcy", (False, True, 3), ValueError),
    ("ec6_negative_years", (True, True, -1), ValueError),
])
class TestCheckBankruptcyStatus(unittest.TestCase):
    pass


# US-17 calculate_account_mix_score(cards, loans, mortgages)
# EC1 no accounts | EC2 one type | EC3 two types | EC4 all three types | EC5 negative (I)
@cases(calculate_account_mix_score, [
    ("ec1_no_accounts", (0, 0, 0), 0),
    ("ec2_one_type", (3, 0, 0), 50),
    ("ec3_two_types", (0, 1, 1), 80),
    ("ec4_three_types", (1, 2, 1), 100),
    ("ec5_negative", (0, -1, 0), ValueError),
])
class TestAccountMixScore(unittest.TestCase):
    pass


# US-18 calculate_credit_history_score(payment, utilisation, length, penalty, category)
# category: EC1 CLEAN | EC2 HISTORIC | EC3 RECENT | EC4 SEVERE above cap | EC5 SEVERE below cap
# EC6 result floored at 0 | invalid: EC7 factor out of range | EC8 negative penalty
# EC9 unknown category
@cases(calculate_credit_history_score, [
    ("ec1_clean", (80, 60, 50, 10, "CLEAN"), 64.5),
    ("ec2_historic", (80, 60, 50, 10, "HISTORIC"), 54.5),
    ("ec3_recent", (80, 60, 50, 10, "RECENT"), 39.5),
    ("ec4_severe_capped", (80, 60, 50, 10, "SEVERE"), 20),
    ("ec5_severe_below_cap", (10, 0, 0, 0, "SEVERE"), 4.5),
    ("ec6_floored", (10, 0, 0, 0, "RECENT"), 0),
    ("ec7_factor_above_100", (101, 50, 50, 0, "CLEAN"), ValueError),
    ("ec7_factor_negative", (50, -1, 50, 0, "CLEAN"), ValueError),
    ("ec8_negative_penalty", (50, 50, 50, -1, "CLEAN"), ValueError),
    ("ec9_unknown_category", (50, 50, 50, 0, "BAD"), ValueError),
])
class TestCreditHistoryScore(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
