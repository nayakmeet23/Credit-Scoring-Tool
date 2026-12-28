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


# US-30 determine_interest_rate(band, amount, term)
# band: EC1 offered band | EC2 VERY_POOR (no offer) | EC3 unknown (I)
# amount: EC4 1,000-4,999 (+2.0) | EC5 5,000-24,999 | EC6 25,000-50,000 (-0.5) | EC7 outside (I)
# term: EC8 12-60 | EC9 61-84 (+1.0) | EC10 outside (I)
@cases(determine_interest_rate, [
    ("ec1_ec5_ec8_standard", ("EXCELLENT", 10000, 48), 5.9),
    ("ec1_ec4_ec8_small_loan", ("GOOD", 3000, 36), 10.9),
    ("ec1_ec6_ec9_large_long", ("FAIR", 30000, 72), 14.4),
    ("ec1_ec5_ec8_poor", ("POOR", 6000, 60), 21.9),
    ("ec2_very_poor", ("VERY_POOR", 6000, 60), None),
    ("ec3_unknown_band", ("AMAZING", 6000, 60), ValueError),
    ("ec7_amount_too_small", ("GOOD", 500, 36), ValueError),
    ("ec7_amount_too_large", ("GOOD", 60000, 36), ValueError),
    ("ec10_term_too_short", ("GOOD", 6000, 6), ValueError),
    ("ec10_term_too_long", ("GOOD", 6000, 120), ValueError),
])
class TestInterestRate(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
