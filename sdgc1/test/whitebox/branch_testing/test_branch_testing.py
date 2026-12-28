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


if __name__ == "__main__":
    unittest.main()
