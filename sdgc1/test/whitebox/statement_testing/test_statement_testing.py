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


if __name__ == "__main__":
    unittest.main()
