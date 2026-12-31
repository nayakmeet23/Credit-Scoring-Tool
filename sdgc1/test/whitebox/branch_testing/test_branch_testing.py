"""White-box testing - Branch Testing (branch / decision coverage, Lab 10).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique: every decision takes both True and False at least once;
decisions are numbered D1, D2, ... in source order. Measured with
coverage.py --branch.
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


# US-28: D1 factor out of range (loop) | D2 poor history and weighted > 40
@cases(calculate_overall_score, [
    ("d1T", (-5, 10, 10), ValueError),
    ("d1F_d2T", (5, 100, 100), 400),
    ("d1F_d2F", (60, 60, 60), 599),
])
class TestOverallScore(unittest.TestCase):
    pass


# US-29: D1 out of range | D2 >= 881 | D3 >= 721 | D4 >= 561 | D5 >= 421
@cases(assign_risk_band, [
    ("d1T", (-1,), ValueError),
    ("d2T", (900,), "EXCELLENT"),
    ("d2F_d3T", (750,), "GOOD"),
    ("d3F_d4T", (600,), "FAIR"),
    ("d4F_d5T", (450,), "POOR"),
    ("d5F", (100,), "VERY_POOR"),
])
class TestRiskBand(unittest.TestCase):
    pass


# US-30: D1 VERY_POOR | D2 unknown | D3 amount | D4 term | D5 < 5,000 | D6 >= 25,000 | D7 > 60
@cases(determine_interest_rate, [
    ("d1T", ("VERY_POOR", 5000, 24), None),
    ("d1F_d2T", ("??", 5000, 24), ValueError),
    ("d2F_d3T", ("FAIR", 50001, 24), ValueError),
    ("d3F_d4T", ("FAIR", 5000, 99), ValueError),
    ("d5T_d7F", ("FAIR", 2500, 24), 15.9),
    ("d5F_d6T_d7T", ("FAIR", 26000, 70), 14.4),
    ("d5F_d6F_d7F", ("FAIR", 10000, 24), 13.9),
])
class TestInterestRate(unittest.TestCase):
    pass


# US-31: D1 invalid score | D2 block/severe | D3 unaffordable | D4 approve rule | D5 >= 561
@cases(make_lending_decision, [
    ("d1T", (1500, "AFFORDABLE", "CLEAR", "CLEAN"), ValueError),
    ("d2T", (800, "AFFORDABLE", "CLEAR", "SEVERE"), "DECLINE"),
    ("d2F_d3T", (800, "UNAFFORDABLE", "CLEAR", "CLEAN"), "DECLINE"),
    ("d3F_d4T", (800, "AFFORDABLE", "CLEAR", "CLEAN"), "APPROVE"),
    ("d4F_d5T", (800, "STRETCHED", "CLEAR", "CLEAN"), "REFER"),
    ("d4F_d5F", (400, "STRETCHED", "CLEAR", "CLEAN"), "DECLINE"),
])
class TestLendingDecision(unittest.TestCase):
    pass


# US-32: D1 negative | D2 VERY_POOR | D3 unknown | D4 < 1,000 | D5 > 50,000
@cases(calculate_max_loan_amount, [
    ("d1T", ("GOOD", 0, -1), ValueError),
    ("d1F_d2T", ("VERY_POOR", 0, 0), 0),
    ("d2F_d3T", ("NONE", 0, 0), ValueError),
    ("d3F_d4T", ("GOOD", 1000, 0), 0),
    ("d4F_d5T", ("GOOD", 200000, 0), 50000),
    ("d4F_d5F", ("GOOD", 20000, 0), 9000),
])
class TestMaxLoanAmount(unittest.TestCase):
    pass


# US-33: D1 unknown decision | D2 level | D3 reason | D4 same | D5 decline->approve below 3
#        D6 level < 2
@cases(apply_manual_override, [
    ("d1T", ("REFER", "NO", 2, REASON), ValueError),
    ("d1F_d2T", ("REFER", "APPROVE", 0, REASON), ValueError),
    ("d2F_d3T", ("REFER", "APPROVE", 2, "short"), ValueError),
    ("d3F_d4T", ("DECLINE", "DECLINE", 2, REASON), "DECLINE"),
    ("d4F_d5T", ("DECLINE", "APPROVE", 2, REASON), PermissionError),
    ("d5F_d6T", ("REFER", "APPROVE", 1, REASON), PermissionError),
    ("d5F_d6F", ("REFER", "APPROVE", 2, REASON), "APPROVE"),
])
class TestManualOverride(unittest.TestCase):
    pass


# US-34: D1 low score | D2 high DTI | D3 adverse | D4 no reasons
@cases(generate_decline_reasons, [
    ("d1T_d2T_d3T_d4F", (400, 0.5, "RECENT"),
     ["LOW_CREDIT_SCORE", "HIGH_DEBT_TO_INCOME", "ADVERSE_CREDIT_HISTORY"]),
    ("d1F_d2F_d3F_d4T", (600, 0.4, "HISTORIC"), ["POLICY_RULES"]),
])
class TestDeclineReasons(unittest.TestCase):
    pass


# US-35: D1 no name | D2 unknown decision | D3 APPROVE | D3a no rate | D4 REFER
@cases(format_credit_report, [
    ("d1T", ("", 0, "B", "REFER", None), ValueError),
    ("d1F_d2T", ("Z", 0, "B", "MAYBE", None), ValueError),
    ("d3T_d3aT", ("Z", 0, "B", "APPROVE", None), ValueError),
    ("d3T_d3aF", ("Z", 0, "B", "APPROVE", 9.9),
     "CREDIT ASSESSMENT REPORT\nApplicant: Z\nScore: 0 / 999 (B)\nDecision: APPROVED at 9.9% APR"),
    ("d3F_d4T", ("Z", 0, "B", "REFER", None),
     "CREDIT ASSESSMENT REPORT\nApplicant: Z\nScore: 0 / 999 (B)\n"
     "Decision: REFERRED for manual underwriting"),
    ("d3F_d4F", ("Z", 0, "B", "DECLINE", None),
     "CREDIT ASSESSMENT REPORT\nApplicant: Z\nScore: 0 / 999 (B)\nDecision: DECLINED"),
])
class TestCreditReport(unittest.TestCase):
    pass


# US-36: D1 empty | D2 loop again | D3 new lowest | D4 new highest | D5 approved
@cases(calculate_portfolio_statistics, [
    ("d1T", ([],), ValueError),
    ("d2T_d3T_d4F_d5F", ([{"score": 600, "decision": "REFER"},
                          {"score": 400, "decision": "DECLINE"}],),
     {"count": 2, "average_score": 500.0, "lowest_score": 400, "highest_score": 600,
      "approval_rate": 0.0}),
    ("d3F_d4T_d5T", ([{"score": 600, "decision": "APPROVE"},
                      {"score": 800, "decision": "APPROVE"}],),
     {"count": 2, "average_score": 700.0, "lowest_score": 600, "highest_score": 800,
      "approval_rate": 1.0}),
])
class TestPortfolioStatistics(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
