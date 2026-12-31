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


# US-31 make_lending_decision(score, affordability, bankruptcy, default)
# EC1 strong + affordable + clear (APPROVE) | EC2 undischarged bankrupt | EC3 SEVERE defaults
# EC4 UNAFFORDABLE | EC5 strong but STRETCHED (REFER) | EC6 strong but HIGH_RISK bankruptcy
# EC7 fair score (REFER) | EC8 low score (DECLINE) | EC9 score outside 0-999 (I)
@cases(make_lending_decision, [
    ("ec1_approve", (800, "AFFORDABLE", "CLEAR", "CLEAN"), "APPROVE"),
    ("ec2_bankrupt", (800, "AFFORDABLE", "BLOCK", "CLEAN"), "DECLINE"),
    ("ec3_severe_defaults", (800, "AFFORDABLE", "CLEAR", "SEVERE"), "DECLINE"),
    ("ec4_unaffordable", (800, "UNAFFORDABLE", "CLEAR", "CLEAN"), "DECLINE"),
    ("ec5_stretched", (800, "STRETCHED", "CLEAR", "CLEAN"), "REFER"),
    ("ec6_high_risk", (800, "AFFORDABLE", "HIGH_RISK", "CLEAN"), "REFER"),
    ("ec7_fair_score", (650, "AFFORDABLE", "CLEAR", "CLEAN"), "REFER"),
    ("ec8_low_score", (500, "AFFORDABLE", "CLEAR", "CLEAN"), "DECLINE"),
    ("ec9_score_too_high", (1000, "AFFORDABLE", "CLEAR", "CLEAN"), ValueError),
    ("ec9_score_negative", (-1, "AFFORDABLE", "CLEAR", "CLEAN"), ValueError),
])
class TestLendingDecision(unittest.TestCase):
    pass


# US-32 calculate_max_loan_amount(band, income, debt)
# EC1 normal limit | EC2 limit under 1,000 | EC3 limit over 50,000 | EC4 VERY_POOR
# EC5 negative amount (I) | EC6 unknown band (I)
@cases(calculate_max_loan_amount, [
    ("ec1_excellent", ("EXCELLENT", 50000, 2000), 28000),
    ("ec1_rounded_down", ("GOOD", 33333, 0), 14900),
    ("ec2_too_small", ("POOR", 5000, 0), 0),
    ("ec3_capped", ("EXCELLENT", 200000, 0), 50000),
    ("ec4_very_poor", ("VERY_POOR", 50000, 0), 0),
    ("ec5_negative_income", ("GOOD", -1, 0), ValueError),
    ("ec5_negative_debt", ("GOOD", 1000, -1), ValueError),
    ("ec6_unknown_band", ("SUPERB", 50000, 0), ValueError),
])
class TestMaxLoanAmount(unittest.TestCase):
    pass


# US-33 apply_manual_override(system, override, level, reason)
# EC1 permitted override | EC2 senior turns DECLINE into APPROVE | EC3 non-senior tries that
# EC4 level 1 override | EC5 same decision | EC6 unknown decision (I) | EC7 level outside 1-3 (I)
# EC8 reason too short (I)
@cases(apply_manual_override, [
    ("ec1_permitted", ("REFER", "APPROVE", 2, "Strong savings history"), "APPROVE"),
    ("ec2_senior", ("DECLINE", "APPROVE", 3, "Verified new employment contract"), "APPROVE"),
    ("ec3_not_senior", ("DECLINE", "APPROVE", 2, "Verified new employment contract"),
     PermissionError),
    ("ec4_level_1", ("REFER", "DECLINE", 1, "Fraud markers on application"), PermissionError),
    ("ec5_same_decision", ("APPROVE", "APPROVE", 1, "Confirmed by phone call"), "APPROVE"),
    ("ec6_unknown_decision", ("REFER", "MAYBE", 2, "Needs more thought"), ValueError),
    ("ec7_level_0", ("REFER", "APPROVE", 0, "Strong savings history"), ValueError),
    ("ec8_short_reason", ("REFER", "APPROVE", 2, "ok"), ValueError),
])
class TestManualOverride(unittest.TestCase):
    pass


# US-34 generate_decline_reasons(score, dti, default_category)
# EC1 low score only | EC2 high DTI only | EC3 adverse history only | EC4 all reasons
# EC5 no reason (policy)
@cases(generate_decline_reasons, [
    ("ec1_low_score", (500, 0.2, "CLEAN"), ["LOW_CREDIT_SCORE"]),
    ("ec2_high_dti", (700, 0.5, "CLEAN"), ["HIGH_DEBT_TO_INCOME"]),
    ("ec3_adverse", (700, 0.2, "RECENT"), ["ADVERSE_CREDIT_HISTORY"]),
    ("ec4_all", (400, 0.7, "SEVERE"),
     ["LOW_CREDIT_SCORE", "HIGH_DEBT_TO_INCOME", "ADVERSE_CREDIT_HISTORY"]),
    ("ec5_policy", (700, 0.2, "HISTORIC"), ["POLICY_RULES"]),
])
class TestDeclineReasons(unittest.TestCase):
    pass


# US-35 format_credit_report(name, score, band, decision, rate)
# EC1 approved with rate | EC2 referred | EC3 declined | EC4 missing name (I)
# EC5 unknown decision (I) | EC6 approved without rate (I)
@cases(format_credit_report, [
    ("ec1_approved", ("Priya Sharma", 983, "EXCELLENT", "APPROVE", 5.9), REPORT_APPROVED),
    ("ec2_referred", ("James Walker", 647, "FAIR", "REFER", None),
     "CREDIT ASSESSMENT REPORT\nApplicant: James Walker\nScore: 647 / 999 (FAIR)\n"
     "Decision: REFERRED for manual underwriting"),
    ("ec3_declined", ("Aisha Khan", 516, "POOR", "DECLINE", None),
     "CREDIT ASSESSMENT REPORT\nApplicant: Aisha Khan\nScore: 516 / 999 (POOR)\n"
     "Decision: DECLINED"),
    ("ec4_missing_name", ("", 500, "POOR", "DECLINE", None), ValueError),
    ("ec5_unknown_decision", ("Tom Li", 741, "GOOD", "PENDING", None), ValueError),
    ("ec6_approve_without_rate", ("Tom Li", 741, "GOOD", "APPROVE", None), ValueError),
])
class TestCreditReport(unittest.TestCase):
    pass


# US-36 calculate_portfolio_statistics(results)
# EC1 one result | EC2 several mixed results | EC3 empty list (I)
@cases(calculate_portfolio_statistics, [
    ("ec1_single", ([{"score": 700, "decision": "APPROVE"}],),
     {"count": 1, "average_score": 700.0, "lowest_score": 700, "highest_score": 700,
      "approval_rate": 1.0}),
    ("ec2_mixed", ([{"score": 700, "decision": "REFER"}, {"score": 500, "decision": "DECLINE"},
                    {"score": 900, "decision": "APPROVE"}],),
     {"count": 3, "average_score": 700.0, "lowest_score": 500, "highest_score": 900,
      "approval_rate": 0.333}),
    ("ec3_empty", ([],), ValueError),
])
class TestPortfolioStatistics(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
