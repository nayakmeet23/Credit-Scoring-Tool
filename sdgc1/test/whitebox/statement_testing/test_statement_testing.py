"""White-box testing - Statement Testing (statement coverage, Lab 10).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique: the smallest set of inputs that executes every statement at
least once (100% statement coverage). Measured with coverage.py.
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

REASON = "Customer provided extra documents"


# US-28: S1 raise | S2 cap at 40 + return
@cases(calculate_overall_score, [
    ("s1_raise", (0, 0, 200), ValueError),
    ("s2_cap_and_return", (0, 100, 100), 400),
])
class TestOverallScore(unittest.TestCase):
    pass


# US-29: one statement per return
@cases(assign_risk_band, [
    ("s1_raise", (1001,), ValueError),
    ("s2_excellent", (999,), "EXCELLENT"),
    ("s3_good", (721,), "GOOD"),
    ("s4_fair", (561,), "FAIR"),
    ("s5_poor", (421,), "POOR"),
    ("s6_very_poor", (1,), "VERY_POOR"),
])
class TestRiskBand(unittest.TestCase):
    pass


# US-30: S1 None | S2 raise band | S3 raise amount | S4 raise term | S5 +2.0 | S6 -0.5
#        S7 +1.0 + return
@cases(determine_interest_rate, [
    ("s1_very_poor", ("VERY_POOR", 0, 0), None),
    ("s2_band", ("X", 5000, 24), ValueError),
    ("s3_amount", ("GOOD", 1, 24), ValueError),
    ("s4_term", ("GOOD", 5000, 1), ValueError),
    ("s5_s7_small_long", ("GOOD", 2000, 72), 11.9),
    ("s6_large", ("GOOD", 30000, 24), 8.4),
])
class TestInterestRate(unittest.TestCase):
    pass


# US-31: S1 raise | S2 DECLINE (block/severe) | S3 DECLINE (unaffordable) | S4 APPROVE
#        S5 REFER | S6 DECLINE (score)
@cases(make_lending_decision, [
    ("s1_raise", (-1, "AFFORDABLE", "CLEAR", "CLEAN"), ValueError),
    ("s2_block", (800, "AFFORDABLE", "BLOCK", "CLEAN"), "DECLINE"),
    ("s3_unaffordable", (800, "UNAFFORDABLE", "CLEAR", "CLEAN"), "DECLINE"),
    ("s4_approve", (800, "AFFORDABLE", "CLEAR", "CLEAN"), "APPROVE"),
    ("s5_refer", (600, "AFFORDABLE", "CLEAR", "CLEAN"), "REFER"),
    ("s6_low_score", (100, "AFFORDABLE", "CLEAR", "CLEAN"), "DECLINE"),
])
class TestLendingDecision(unittest.TestCase):
    pass


# US-32: S1 raise amounts | S2 0 (very poor) | S3 raise band | S4 0 (small) | S5 cap | S6 round
@cases(calculate_max_loan_amount, [
    ("s1_raise", ("GOOD", -5, 0), ValueError),
    ("s2_very_poor", ("VERY_POOR", 10, 0), 0),
    ("s3_band", ("Z", 10, 0), ValueError),
    ("s4_small", ("POOR", 10, 0), 0),
    ("s5_cap", ("EXCELLENT", 1000000, 0), 50000),
    ("s6_rounded", ("FAIR", 10050, 0), 3000),
])
class TestMaxLoanAmount(unittest.TestCase):
    pass


# US-33: S1 raise decision | S2 raise level | S3 raise reason | S4 return same
#        S5 raise senior | S6 raise level 2 | S7 return override
@cases(apply_manual_override, [
    ("s1_decision", ("YES", "REFER", 2, REASON), ValueError),
    ("s2_level", ("REFER", "APPROVE", 9, REASON), ValueError),
    ("s3_reason", ("REFER", "APPROVE", 2, ""), ValueError),
    ("s4_same", ("REFER", "REFER", 1, REASON), "REFER"),
    ("s5_senior_needed", ("DECLINE", "APPROVE", 1, REASON), PermissionError),
    ("s6_level_2_needed", ("APPROVE", "REFER", 1, REASON), PermissionError),
    ("s7_override", ("APPROVE", "REFER", 2, REASON), "REFER"),
])
class TestManualOverride(unittest.TestCase):
    pass


# US-34: S1-S3 append all three reasons | S4 POLICY_RULES
@cases(generate_decline_reasons, [
    ("s1_s3_all", (100, 0.9, "SEVERE"),
     ["LOW_CREDIT_SCORE", "HIGH_DEBT_TO_INCOME", "ADVERSE_CREDIT_HISTORY"]),
    ("s4_policy", (900, 0.1, "CLEAN"), ["POLICY_RULES"]),
])
class TestDeclineReasons(unittest.TestCase):
    pass


# US-35: S1 raise name | S2 raise decision | S3 raise no rate | S4 approved | S5 referred
#        S6 declined
@cases(format_credit_report, [
    ("s1_name", ("", 1, "X", "DECLINE", None), ValueError),
    ("s2_decision", ("N", 1, "X", "?", None), ValueError),
    ("s3_no_rate", ("N", 1, "X", "APPROVE", None), ValueError),
    ("s4_approved", ("N", 1, "X", "APPROVE", 5.0),
     "CREDIT ASSESSMENT REPORT\nApplicant: N\nScore: 1 / 999 (X)\nDecision: APPROVED at 5.0% APR"),
    ("s5_referred", ("N", 1, "X", "REFER", None),
     "CREDIT ASSESSMENT REPORT\nApplicant: N\nScore: 1 / 999 (X)\n"
     "Decision: REFERRED for manual underwriting"),
    ("s6_declined", ("N", 1, "X", "DECLINE", None),
     "CREDIT ASSESSMENT REPORT\nApplicant: N\nScore: 1 / 999 (X)\nDecision: DECLINED"),
])
class TestCreditReport(unittest.TestCase):
    pass


# US-36: S1 raise | S2 loop body incl. lowest, highest and approved updates + return
@cases(calculate_portfolio_statistics, [
    ("s1_empty", ([],), ValueError),
    ("s2_loop", ([{"score": 500, "decision": "APPROVE"}],),
     {"count": 1, "average_score": 500.0, "lowest_score": 500, "highest_score": 500,
      "approval_rate": 1.0}),
])
class TestPortfolioStatistics(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
