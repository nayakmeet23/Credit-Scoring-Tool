"""White-box testing - Condition Testing (truth tables).
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Technique (Lab 9): every decision (if / elif / while) is split into its
simple conditions c1, c2, ... and the truth table of all 2^n combinations is
built. Each feasible combination is one test case; impossible combinations
are listed as infeasible with the reason. Each test runs the function under
test_support.truth_table, which evaluates every simple condition at the
decision line (ignoring short-circuiting) and checks that the claimed
combination really happened before checking the result.
Tool: unittest + coverage.py --branch.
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
from test_support.truth_table import truth_table


# US-10 calculate_payment_history_score - 3 decision(s)
#   D1: on_time_payments < 0 or late_payments < 0 or missed_payments < 0   [c1 = on_time_payments < 0, c2 = late_payments < 0, c3 = missed_payments < 0]
#   D2: total == 0   [c1 = total == 0]
#   D3: score < 0   [c1 = score < 0]
@truth_table(calculate_payment_history_score, "D1", [
    ("TTT", (-1, -1, -1), ValueError),
    ("TTF", (-2, -1, 10), ValueError),
    ("TFT", (-1, 1, -2), ValueError),
    ("TFF", (-1, 0, 0), ValueError),
    ("FTT", (4, -2, -1), ValueError),
    ("FTF", (5, -1, 1), ValueError),
    ("FFT", (5, 1, -1), ValueError),
    ("FFF", (1, 4, 0), 0.0),
])
@truth_table(calculate_payment_history_score, "D2", [
    ("T", (0, 0, 0), 50),
    ("F", (1, 4, 0), 0.0),
])
@truth_table(calculate_payment_history_score, "D3", [
    ("T", (1, 5, 0), 0),
    ("F", (1, 4, 0), 0.0),
])
class TestCalculatePaymentHistoryScoreConditions(unittest.TestCase):
    pass


# US-11 calculate_credit_utilisation - 3 decision(s)
#   D1: total_balance < 0 or total_limit < 0   [c1 = total_balance < 0, c2 = total_limit < 0]
#   D2: total_limit == 0   [c1 = total_limit == 0]
#   D3: total_balance > 0   [c1 = total_balance > 0]
@truth_table(calculate_credit_utilisation, "D1", [
    ("TT", (-5, -5), ValueError),
    ("TF", (-1, 0), ValueError),
    ("FT", (0, -1), ValueError),
    ("FF", (0, 0), 0.0),
])
@truth_table(calculate_credit_utilisation, "D2", [
    ("T", (0, 0), 0.0),
    ("F", (0, 1), 0.0),
])
@truth_table(calculate_credit_utilisation, "D3", [
    ("T", (1, 0), ValueError),
    ("F", (0, 0), 0.0),
])
class TestCalculateCreditUtilisationConditions(unittest.TestCase):
    pass


# US-12 score_credit_utilisation - 6 decision(s)
#   D1: utilisation < 0   [c1 = utilisation < 0]
#   D2: utilisation <= 0.10   [c1 = utilisation <= 0.10]
#   D3: utilisation <= 0.30   [c1 = utilisation <= 0.30]
#   D4: utilisation <= 0.50   [c1 = utilisation <= 0.50]
#   D5: utilisation <= 0.75   [c1 = utilisation <= 0.75]
#   D6: utilisation <= 1.00   [c1 = utilisation <= 1.00]
@truth_table(score_credit_utilisation, "D1", [
    ("T", (-1,), ValueError),
    ("F", (0,), 100),
])
@truth_table(score_credit_utilisation, "D2", [
    ("T", (0,), 100),
    ("F", (1,), 10),
])
@truth_table(score_credit_utilisation, "D3", [
    ("T", (0.3,), 80),
    ("F", (1,), 10),
])
@truth_table(score_credit_utilisation, "D4", [
    ("T", (0.5,), 60),
    ("F", (1,), 10),
])
@truth_table(score_credit_utilisation, "D5", [
    ("T", (0.7,), 30),
    ("F", (1,), 10),
])
@truth_table(score_credit_utilisation, "D6", [
    ("T", (1,), 10),
    ("F", (2,), 0),
])
class TestScoreCreditUtilisationConditions(unittest.TestCase):
    pass


# US-13 score_credit_history_length - 7 decision(s)
#   D1: oldest_account_months < 0 or average_account_months < 0   [c1 = oldest_account_months < 0, c2 = average_account_months < 0]
#   D2: average_account_months > oldest_account_months   [c1 = average_account_months > oldest_account_months]
#   D3: oldest_account_months < 6   [c1 = oldest_account_months < 6]
#   D4: oldest_account_months >= 120   [c1 = oldest_account_months >= 120]
#   D5: oldest_account_months >= 60   [c1 = oldest_account_months >= 60]
#   D6: oldest_account_months >= 24   [c1 = oldest_account_months >= 24]
#   D7: average_account_months < 12   [c1 = average_account_months < 12]
@truth_table(score_credit_history_length, "D1", [
    ("TT", (-3, -4), ValueError),
    ("TF", (-3, 0), ValueError),
    ("FT", (0, -1), ValueError),
    ("FF", (5, 5), 0),
])
@truth_table(score_credit_history_length, "D2", [
    ("T", (3, 4), ValueError),
    ("F", (5, 5), 0),
])
@truth_table(score_credit_history_length, "D3", [
    ("T", (5, 5), 0),
    ("F", (6, 6), 10),
])
@truth_table(score_credit_history_length, "D4", [
    ("T", (217, 4), 85),
    ("F", (6, 6), 10),
])
@truth_table(score_credit_history_length, "D5", [
    ("T", (65, 6), 60),
    ("F", (6, 6), 10),
])
@truth_table(score_credit_history_length, "D6", [
    ("T", (40, 8), 35),
    ("F", (6, 6), 10),
])
@truth_table(score_credit_history_length, "D7", [
    ("T", (6, 6), 10),
    ("F", (50, 50), 50),
])
class TestScoreCreditHistoryLengthConditions(unittest.TestCase):
    pass


# US-14 calculate_enquiry_penalty - 4 decision(s)
#   D1: hard_searches_6m < 0 or months_since_last_search < 0   [c1 = hard_searches_6m < 0, c2 = months_since_last_search < 0]
#   D2: hard_searches_6m == 0   [c1 = hard_searches_6m == 0]
#   D3: hard_searches_6m <= 5   [c1 = hard_searches_6m <= 5]
#   D4: months_since_last_search >= 3   [c1 = months_since_last_search >= 3]
@truth_table(calculate_enquiry_penalty, "D1", [
    ("TT", (-1, -2), ValueError),
    ("TF", (-1, 0), ValueError),
    ("FT", (1, -1), ValueError),
    ("FF", (4, 2), 40),
])
@truth_table(calculate_enquiry_penalty, "D2", [
    ("T", (0, 0), 0),
    ("F", (4, 2), 40),
])
@truth_table(calculate_enquiry_penalty, "D3", [
    ("T", (4, 2), 40),
    ("F", (6, 0), 50),
])
@truth_table(calculate_enquiry_penalty, "D4", [
    ("T", (4, 3), 20),
    ("F", (4, 2), 40),
])
class TestCalculateEnquiryPenaltyConditions(unittest.TestCase):
    pass


# US-15 assess_default_record - 4 decision(s)
#   D1: defaults_count < 0 or months_since_last_adverse < 0   [c1 = defaults_count < 0, c2 = months_since_last_adverse < 0]
#   D2: defaults_count == 0 and not has_ccj   [c1 = defaults_count == 0, c2 = not has_ccj]
#   D3: has_ccj and months_since_last_adverse < 72   [c1 = has_ccj, c2 = months_since_last_adverse < 72]
#   D4: defaults_count >= 3 or months_since_last_adverse < 12   [c1 = defaults_count >= 3, c2 = months_since_last_adverse < 12]
@truth_table(assess_default_record, "D1", [
    ("TT", (-1, -1, False), ValueError),
    ("TF", (-1, 4, True), ValueError),
    ("FT", (0, -1, True), ValueError),
    ("FF", (0, 5, True), 'SEVERE'),
])
@truth_table(assess_default_record, "D2", [
    ("TT", (0, 0, False), 'CLEAN'),
    ("TF", (0, 5, True), 'SEVERE'),
    ("FT", (2, 3, False), 'RECENT'),
    ("FF", (5, 5, True), 'SEVERE'),
])
@truth_table(assess_default_record, "D3", [
    ("TT", (0, 5, True), 'SEVERE'),
    ("TF", (0, 72, True), 'HISTORIC'),
    ("FT", (2, 3, False), 'RECENT'),
    ("FF", (4, 90, False), 'RECENT'),
])
@truth_table(assess_default_record, "D4", [
    ("TT", (6, 4, False), 'RECENT'),
    ("TF", (4, 90, True), 'RECENT'),
    ("FT", (2, 3, False), 'RECENT'),
    ("FF", (0, 72, True), 'HISTORIC'),
])
class TestAssessDefaultRecordConditions(unittest.TestCase):
    pass


# US-16 check_bankruptcy_status - 5 decision(s)
#   D1: years_since_discharge < 0   [c1 = years_since_discharge < 0]
#   D2: is_discharged and not is_bankrupt   [c1 = is_discharged, c2 = not is_bankrupt]
#   D3: not is_bankrupt   [c1 = not is_bankrupt]
#   D4: not is_discharged   [c1 = not is_discharged]
#   D5: years_since_discharge < 6   [c1 = years_since_discharge < 6]
@truth_table(check_bankruptcy_status, "D1", [
    ("T", (True, True, -1), ValueError),
    ("F", (True, True, 0), 'HIGH_RISK'),
])
@truth_table(check_bankruptcy_status, "D2", [
    ("TT", (False, True, 6), ValueError),
    ("TF", (True, True, 0), 'HIGH_RISK'),
    ("FT", (False, False, 0), 'CLEAR'),
    ("FF", (True, False, 0), 'BLOCK'),
])
@truth_table(check_bankruptcy_status, "D3", [
    ("T", (False, False, 0), 'CLEAR'),
    ("F", (True, True, 0), 'HIGH_RISK'),
])
@truth_table(check_bankruptcy_status, "D4", [
    ("T", (True, False, 0), 'BLOCK'),
    ("F", (True, True, 0), 'HIGH_RISK'),
])
@truth_table(check_bankruptcy_status, "D5", [
    ("T", (True, True, 0), 'HIGH_RISK'),
    ("F", (True, True, 6), 'CLEAR'),
])
class TestCheckBankruptcyStatusConditions(unittest.TestCase):
    pass


# US-17 calculate_account_mix_score - 4 decision(s)
#   D1: credit_cards < 0 or loans < 0 or mortgages < 0   [c1 = credit_cards < 0, c2 = loans < 0, c3 = mortgages < 0]
#   D2: credit_cards > 0   [c1 = credit_cards > 0]
#   D3: loans > 0   [c1 = loans > 0]
#   D4: mortgages > 0   [c1 = mortgages > 0]
@truth_table(calculate_account_mix_score, "D1", [
    ("TTT", (-1, -1, -1), ValueError),
    ("TTF", (-1, -1, 4), ValueError),
    ("TFT", (-1, 3, -1), ValueError),
    ("TFF", (-1, 0, 0), ValueError),
    ("FTT", (1, -1, -1), ValueError),
    ("FTF", (1, -1, 1), ValueError),
    ("FFT", (1, 1, -1), ValueError),
    ("FFF", (0, 0, 0), 0),
])
@truth_table(calculate_account_mix_score, "D2", [
    ("T", (1, 0, 0), 50),
    ("F", (0, 0, 0), 0),
])
@truth_table(calculate_account_mix_score, "D3", [
    ("T", (0, 1, 0), 50),
    ("F", (0, 0, 0), 0),
])
@truth_table(calculate_account_mix_score, "D4", [
    ("T", (0, 0, 1), 50),
    ("F", (0, 0, 0), 0),
])
class TestCalculateAccountMixScoreConditions(unittest.TestCase):
    pass


# US-18 calculate_credit_history_score - 8 decision(s)
#   D1: value < 0 or value > 100   [c1 = value < 0, c2 = value > 100]
#   D2: enquiry_penalty < 0   [c1 = enquiry_penalty < 0]
#   D3: default_category == "SEVERE"   [c1 = default_category == "SEVERE"]
#   D4: score > 20   [c1 = score > 20]
#   D5: default_category == "RECENT"   [c1 = default_category == "RECENT"]
#   D6: default_category == "HISTORIC"   [c1 = default_category == "HISTORIC"]
#   D7: default_category != "CLEAN"   [c1 = default_category != "CLEAN"]
#   D8: score < 0   [c1 = score < 0]
@truth_table(calculate_credit_history_score, "D1", [
    ("TF", (0, 0, -1, 0, 'CLEAN'), ValueError),
    ("FT", (101, 0, 0, 0, 'CLEAN'), ValueError),
    ("FF", (0, 0, 0, 0, 'CLEAN'), 0.0),
], infeasible={
    "TT": "the two conditions contradict: value < 0 and value > 100 cannot both be true",
})
@truth_table(calculate_credit_history_score, "D2", [
    ("T", (0, 0, 0, -1, 'CLEAN'), ValueError),
    ("F", (0, 0, 0, 0, 'CLEAN'), 0.0),
])
@truth_table(calculate_credit_history_score, "D3", [
    ("T", (10, 0, 0, 0, 'SEVERE'), 4.5),
    ("F", (0, 0, 0, 0, 'CLEAN'), 0.0),
])
@truth_table(calculate_credit_history_score, "D4", [
    ("T", (4, 28, 96, 4, 'SEVERE'), 20),
    ("F", (10, 0, 0, 0, 'SEVERE'), 4.5),
])
@truth_table(calculate_credit_history_score, "D5", [
    ("T", (0, 0, 0, 0, 'RECENT'), 0),
    ("F", (0, 0, 0, 0, 'CLEAN'), 0.0),
])
@truth_table(calculate_credit_history_score, "D6", [
    ("T", (5, 5, 5, 0, 'HISTORIC'), 0),
    ("F", (0, 0, 0, 0, 'CLEAN'), 0.0),
])
@truth_table(calculate_credit_history_score, "D7", [
    ("T", (0, 0, 0, 10, 'GOOD'), ValueError),
    ("F", (0, 0, 0, 0, 'CLEAN'), 0.0),
])
@truth_table(calculate_credit_history_score, "D8", [
    ("T", (0, 0, 0, 5, 'CLEAN'), 0),
    ("F", (0, 0, 0, 0, 'CLEAN'), 0.0),
])
class TestCalculateCreditHistoryScoreConditions(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
