"""Black-box testing - Boundary Value Analysis (BVA).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique: for every boundary in the specification we test just below, on
and just above it. Tool: Python unittest (run with coverage.py).
"""

import unittest

from credit_scoring.decision import LendingDecisionEngine
apply_manual_override = LendingDecisionEngine.apply_manual_override
assign_risk_band = LendingDecisionEngine.assign_risk_band
calculate_max_loan_amount = LendingDecisionEngine.calculate_max_loan_amount
calculate_overall_score = LendingDecisionEngine.calculate_overall_score
calculate_portfolio_statistics = LendingDecisionEngine.calculate_portfolio_statistics
determine_interest_rate = LendingDecisionEngine.determine_interest_rate
format_credit_report = LendingDecisionEngine.format_credit_report
generate_decline_reasons = LendingDecisionEngine.generate_decline_reasons
make_lending_decision = LendingDecisionEngine.make_lending_decision
from test_support.cases import cases


# US-28 boundaries: factors 0/100 (-1/101), history 19/20 (cap), weighted score 40
@cases(calculate_overall_score, [
    ("all_0", (0, 0, 0), 0),
    ("all_100", (100, 100, 100), 999),
    ("history_minus_1", (-1, 0, 0), ValueError),
    ("history_101", (101, 0, 0), ValueError),
    ("history_19_capped", (19, 100, 100), 400),
    ("history_20_not_capped", (20, 100, 100), 599),
    ("history_21", (21, 100, 100), 604),
    ("weighted_exactly_40", (10, 50, 100), 400),
    ("weighted_just_above_40", (10, 51, 100), 400),
    ("weighted_just_below_40", (10, 49, 100), 397),
])
class TestOverallScore(unittest.TestCase):
    pass


# US-29 boundaries: 0, 420/421, 560/561, 720/721, 880/881, 999
@cases(assign_risk_band, [
    ("minus_1", (-1,), ValueError),
    ("score_0", (0,), "VERY_POOR"),
    ("score_420", (420,), "VERY_POOR"),
    ("score_421", (421,), "POOR"),
    ("score_560", (560,), "POOR"),
    ("score_561", (561,), "FAIR"),
    ("score_720", (720,), "FAIR"),
    ("score_721", (721,), "GOOD"),
    ("score_880", (880,), "GOOD"),
    ("score_881", (881,), "EXCELLENT"),
    ("score_999", (999,), "EXCELLENT"),
    ("score_1000", (1000,), ValueError),
])
class TestRiskBand(unittest.TestCase):
    pass


# US-30 boundaries: amount 999/1,000, 4,999/5,000, 24,999/25,000, 50,000/50,001;
# term 11/12, 60/61, 84/85
@cases(determine_interest_rate, [
    ("amount_999", ("GOOD", 999, 36), ValueError),
    ("amount_1000", ("GOOD", 1000, 36), 10.9),
    ("amount_4999", ("GOOD", 4999, 36), 10.9),
    ("amount_5000", ("GOOD", 5000, 36), 8.9),
    ("amount_24999", ("GOOD", 24999, 36), 8.9),
    ("amount_25000", ("GOOD", 25000, 36), 8.4),
    ("amount_50000", ("GOOD", 50000, 36), 8.4),
    ("amount_50001", ("GOOD", 50001, 36), ValueError),
    ("term_11", ("GOOD", 10000, 11), ValueError),
    ("term_12", ("GOOD", 10000, 12), 8.9),
    ("term_60", ("GOOD", 10000, 60), 8.9),
    ("term_61", ("GOOD", 10000, 61), 9.9),
    ("term_84", ("GOOD", 10000, 84), 9.9),
    ("term_85", ("GOOD", 10000, 85), ValueError),
])
class TestInterestRate(unittest.TestCase):
    pass


# US-31 boundaries: score 0/999 (-1/1000), 560/561 and 720/721
@cases(make_lending_decision, [
    ("score_minus_1", (-1, "AFFORDABLE", "CLEAR", "CLEAN"), ValueError),
    ("score_0", (0, "AFFORDABLE", "CLEAR", "CLEAN"), "DECLINE"),
    ("score_560", (560, "AFFORDABLE", "CLEAR", "CLEAN"), "DECLINE"),
    ("score_561", (561, "AFFORDABLE", "CLEAR", "CLEAN"), "REFER"),
    ("score_720", (720, "AFFORDABLE", "CLEAR", "CLEAN"), "REFER"),
    ("score_721", (721, "AFFORDABLE", "CLEAR", "CLEAN"), "APPROVE"),
    ("score_999", (999, "AFFORDABLE", "CLEAR", "CLEAN"), "APPROVE"),
    ("score_1000", (1000, "AFFORDABLE", "CLEAR", "CLEAN"), ValueError),
])
class TestLendingDecision(unittest.TestCase):
    pass


# US-32 boundaries: limit around 1,000 and 50,000; income 0, debt equal to the limit
@cases(calculate_max_loan_amount, [
    ("limit_999_99", ("FAIR", 3333.3, 0), 0),
    ("limit_1000_2", ("FAIR", 3334, 0), 1000),
    ("limit_49999_99", ("EXCELLENT", 83333.3, 0), 49900),
    ("limit_50000", ("EXCELLENT", 83333.34, 0), 50000),
    ("limit_50000_02", ("EXCELLENT", 83333.37, 0), 50000),
    ("income_0", ("GOOD", 0, 0), 0),
    ("debt_equals_limit", ("GOOD", 40000, 18000), 0),
    ("income_minus_1", ("GOOD", -1, 0), ValueError),
])
class TestMaxLoanAmount(unittest.TestCase):
    pass


# US-33 boundaries: level 0/1/2/3/4, reason length 9/10 (after stripping)
@cases(apply_manual_override, [
    ("level_0", ("REFER", "APPROVE", 0, "0123456789"), ValueError),
    ("level_1", ("REFER", "APPROVE", 1, "0123456789"), PermissionError),
    ("level_2", ("REFER", "APPROVE", 2, "0123456789"), "APPROVE"),
    ("level_2_decline_to_approve", ("DECLINE", "APPROVE", 2, "0123456789"), PermissionError),
    ("level_3_decline_to_approve", ("DECLINE", "APPROVE", 3, "0123456789"), "APPROVE"),
    ("level_4", ("REFER", "APPROVE", 4, "0123456789"), ValueError),
    ("reason_9_chars", ("REFER", "APPROVE", 2, "012345678"), ValueError),
    ("reason_10_chars", ("REFER", "APPROVE", 2, "0123456789"), "APPROVE"),
    ("reason_9_chars_with_spaces", ("REFER", "APPROVE", 2, "  012345678  "), ValueError),
])
class TestManualOverride(unittest.TestCase):
    pass


# US-34 boundaries: score 560/561, DTI 0.4499/0.45
@cases(generate_decline_reasons, [
    ("score_560", (560, 0.1, "CLEAN"), ["LOW_CREDIT_SCORE"]),
    ("score_561", (561, 0.1, "CLEAN"), ["POLICY_RULES"]),
    ("dti_0_4499", (600, 0.4499, "CLEAN"), ["POLICY_RULES"]),
    ("dti_0_45", (600, 0.45, "CLEAN"), ["HIGH_DEBT_TO_INCOME"]),
])
class TestDeclineReasons(unittest.TestCase):
    pass


# US-35 boundaries: name length 0/1, score 0 and 999, rate 0.0
@cases(format_credit_report, [
    ("name_length_0", ("", 0, "VERY_POOR", "DECLINE", None), ValueError),
    ("name_length_1", ("A", 0, "VERY_POOR", "DECLINE", None),
     "CREDIT ASSESSMENT REPORT\nApplicant: A\nScore: 0 / 999 (VERY_POOR)\nDecision: DECLINED"),
    ("score_999_rate_0", ("B", 999, "EXCELLENT", "APPROVE", 0.0),
     "CREDIT ASSESSMENT REPORT\nApplicant: B\nScore: 999 / 999 (EXCELLENT)\n"
     "Decision: APPROVED at 0.0% APR"),
])
class TestCreditReport(unittest.TestCase):
    pass


# US-36 boundaries: list size 0/1/2, equal scores
@cases(calculate_portfolio_statistics, [
    ("size_0", ([],), ValueError),
    ("size_1", ([{"score": 0, "decision": "DECLINE"}],),
     {"count": 1, "average_score": 0.0, "lowest_score": 0, "highest_score": 0,
      "approval_rate": 0.0}),
    ("size_2_equal_scores", ([{"score": 999, "decision": "APPROVE"},
                              {"score": 999, "decision": "APPROVE"}],),
     {"count": 2, "average_score": 999.0, "lowest_score": 999, "highest_score": 999,
      "approval_rate": 1.0}),
])
class TestPortfolioStatistics(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
