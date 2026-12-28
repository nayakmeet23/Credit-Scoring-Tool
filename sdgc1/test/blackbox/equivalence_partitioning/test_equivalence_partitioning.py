"""Black-box testing - Equivalence Partitioning (EP).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique: each input domain is split into equivalence classes (ECs) that
the specification treats the same way; one representative value is tested
per valid (V) and invalid (I) class. Tool: Python unittest (+ coverage.py).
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

REPORT_APPROVED = ("CREDIT ASSESSMENT REPORT\nApplicant: Priya Sharma\n"
                   "Score: 983 / 999 (EXCELLENT)\nDecision: APPROVED at 5.9% APR")


# US-28 calculate_overall_score(history, affordability, stability)
# EC1 normal history (>= 20) | EC2 poor history (< 20) with high weighted score (capped)
# EC3 poor history, low weighted score | EC4 a factor below 0 (I) | EC5 a factor above 100 (I)
@cases(calculate_overall_score, [
    ("ec1_normal", (80, 75, 60), 744),
    ("ec1_perfect", (100, 100, 100), 999),
    ("ec2_poor_history_capped", (10, 100, 100), 400),
    ("ec3_poor_history_low", (10, 50, 20), 240),
    ("ec4_negative_factor", (50, -1, 50), ValueError),
    ("ec5_factor_above_100", (50, 50, 101), ValueError),
])
class TestOverallScore(unittest.TestCase):
    pass


# US-29 assign_risk_band(score)
# EC1 881-999 | EC2 721-880 | EC3 561-720 | EC4 421-560 | EC5 0-420 | EC6 < 0 (I) | EC7 > 999 (I)
@cases(assign_risk_band, [
    ("ec1_excellent", (950,), "EXCELLENT"),
    ("ec2_good", (800,), "GOOD"),
    ("ec3_fair", (650,), "FAIR"),
    ("ec4_poor", (500,), "POOR"),
    ("ec5_very_poor", (200,), "VERY_POOR"),
    ("ec6_negative", (-5,), ValueError),
    ("ec7_above_999", (1200,), ValueError),
])
class TestRiskBand(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
