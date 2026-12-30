"""White-box testing - Condition Testing (truth tables).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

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
from test_support.truth_table import truth_table


# US-28 calculate_overall_score - 2 decision(s)
#   D1: value < 0 or value > 100   [c1 = value < 0, c2 = value > 100]
#   D2: credit_history_score < 20 and weighted > 40   [c1 = credit_history_score < 20, c2 = weighted > 40]
@truth_table(calculate_overall_score, "D1", [
    ("TF", (-1, 0, 0), ValueError),
    ("FT", (101, 0, 0), ValueError),
    ("FF", (0, 0, 0), 0),
], infeasible={
    "TT": "the two conditions contradict: value < 0 and value > 100 cannot both be true",
})
@truth_table(calculate_overall_score, "D2", [
    ("TT", (7, 83, 86), 400),
    ("TF", (0, 0, 0), 0),
    ("FT", (81, 7, 6), 438),
    ("FF", (43, 5, 8), 246),
])
class TestCalculateOverallScoreConditions(unittest.TestCase):
    pass


# US-29 assign_risk_band - 5 decision(s)
#   D1: score < 0 or score > 999   [c1 = score < 0, c2 = score > 999]
#   D2: score >= 881   [c1 = score >= 881]
#   D3: score >= 721   [c1 = score >= 721]
#   D4: score >= 561   [c1 = score >= 561]
#   D5: score >= 421   [c1 = score >= 421]
@truth_table(assign_risk_band, "D1", [
    ("TF", (-1,), ValueError),
    ("FT", (1000,), ValueError),
    ("FF", (0,), 'VERY_POOR'),
], infeasible={
    "TT": "the two conditions contradict: score < 0 and score > 999 cannot both be true",
})
@truth_table(assign_risk_band, "D2", [
    ("T", (881,), 'EXCELLENT'),
    ("F", (0,), 'VERY_POOR'),
])
@truth_table(assign_risk_band, "D3", [
    ("T", (721,), 'GOOD'),
    ("F", (0,), 'VERY_POOR'),
])
@truth_table(assign_risk_band, "D4", [
    ("T", (561,), 'FAIR'),
    ("F", (0,), 'VERY_POOR'),
])
@truth_table(assign_risk_band, "D5", [
    ("T", (421,), 'POOR'),
    ("F", (0,), 'VERY_POOR'),
])
class TestAssignRiskBandConditions(unittest.TestCase):
    pass


# US-30 determine_interest_rate - 7 decision(s)
#   D1: risk_band == "VERY_POOR"   [c1 = risk_band == "VERY_POOR"]
#   D2: risk_band not in BASE_RATES   [c1 = risk_band not in BASE_RATES]
#   D3: loan_amount < MIN_LOAN or loan_amount > MAX_LOAN   [c1 = loan_amount < MIN_LOAN, c2 = loan_amount > MAX_LOAN]
#   D4: term_months < MIN_TERM_MONTHS or term_months > MAX_TERM_MONTHS   [c1 = term_months < MIN_TERM_MONTHS, c2 = term_months > MAX_TERM_MONTHS]
#   D5: loan_amount < 5000   [c1 = loan_amount < 5000]
#   D6: loan_amount >= 25000   [c1 = loan_amount >= 25000]
#   D7: term_months > 60   [c1 = term_months > 60]
@truth_table(determine_interest_rate, "D1", [
    ("T", ('VERY_POOR', 1, 1), None),
    ("F", ('X', 5000, 24), ValueError),
])
@truth_table(determine_interest_rate, "D2", [
    ("T", ('X', 5000, 24), ValueError),
    ("F", ('GOOD', 1, 24), ValueError),
])
@truth_table(determine_interest_rate, "D3", [
    ("TF", ('GOOD', 1, 24), ValueError),
    ("FT", ('GOOD', 51782, 2), ValueError),
    ("FF", ('GOOD', 6000, 6), ValueError),
], infeasible={
    "TT": "the two conditions contradict: loan_amount < 1000 and loan_amount > 50000 cannot both be true",
})
@truth_table(determine_interest_rate, "D4", [
    ("TF", ('GOOD', 6000, 6), ValueError),
    ("FT", ('FAIR', 9103, 85), ValueError),
    ("FF", ('GOOD', 1000, 36), 10.9),
], infeasible={
    "TT": "the two conditions contradict: term_months < 12 and term_months > 84 cannot both be true",
})
@truth_table(determine_interest_rate, "D5", [
    ("T", ('GOOD', 1000, 36), 10.9),
    ("F", ('GOOD', 5000, 36), 8.9),
])
@truth_table(determine_interest_rate, "D6", [
    ("T", ('GOOD', 25000, 36), 8.4),
    ("F", ('GOOD', 5000, 36), 8.9),
])
@truth_table(determine_interest_rate, "D7", [
    ("T", ('FAIR', 4000, 72), 16.9),
    ("F", ('GOOD', 1000, 36), 10.9),
])
class TestDetermineInterestRateConditions(unittest.TestCase):
    pass


# US-31 make_lending_decision - 5 decision(s)
#   D1: score < 0 or score > 999   [c1 = score < 0, c2 = score > 999]
#   D2: bankruptcy_status == "BLOCK" or default_category == "SEVERE"   [c1 = bankruptcy_status == "BLOCK", c2 = default_category == "SEVERE"]
#   D3: affordability_status == "UNAFFORDABLE"   [c1 = affordability_status == "UNAFFORDABLE"]
#   D4: score >= 721 and affordability_status == "AFFORDABLE" and bankruptcy_status == "CLEAR"   [c1 = score >= 721, c2 = affordability_status == "AFFORDABLE", c3 = bankruptcy_status == "CLEAR"]
#   D5: score >= 561   [c1 = score >= 561]
@truth_table(make_lending_decision, "D1", [
    ("TF", (-5, 'STRETCHED', 'BLOCK', 'CLEAN'), ValueError),
    ("FT", (1000, 'AFFORDABLE', 'CLEAR', 'CLEAN'), ValueError),
    ("FF", (2, 'STRETCHED', 'BLOCK', 'CLEAN'), 'DECLINE'),
], infeasible={
    "TT": "the two conditions contradict: score < 0 and score > 999 cannot both be true",
})
@truth_table(make_lending_decision, "D2", [
    ("TT", (71, 'STRETCHED', 'BLOCK', 'SEVERE'), 'DECLINE'),
    ("TF", (2, 'STRETCHED', 'BLOCK', 'CLEAN'), 'DECLINE'),
    ("FT", (603, 'STRETCHED', 'CLEAR', 'SEVERE'), 'DECLINE'),
    ("FF", (0, 'AFFORDABLE', 'CLEAR', 'CLEAN'), 'DECLINE'),
])
@truth_table(make_lending_decision, "D3", [
    ("T", (900, 'UNAFFORDABLE', 'CLEAR', 'CLEAN'), 'DECLINE'),
    ("F", (0, 'AFFORDABLE', 'CLEAR', 'CLEAN'), 'DECLINE'),
])
@truth_table(make_lending_decision, "D4", [
    ("TTT", (721, 'AFFORDABLE', 'CLEAR', 'CLEAN'), 'APPROVE'),
    ("TTF", (800, 'AFFORDABLE', 'HIGH_RISK', 'CLEAN'), 'REFER'),
    ("TFT", (900, 'STRETCHED', 'CLEAR', 'CLEAN'), 'REFER'),
    ("TFF", (888, 'STRETCHED', 'HIGH_RISK', 'CLEAN'), 'REFER'),
    ("FTT", (0, 'AFFORDABLE', 'CLEAR', 'CLEAN'), 'DECLINE'),
    ("FTF", (12, 'AFFORDABLE', 'HIGH_RISK', 'CLEAN'), 'DECLINE'),
    ("FFT", (28, 'STRETCHED', 'CLEAR', 'RECENT'), 'DECLINE'),
    ("FFF", (94, 'STRETCHED', 'HIGH_RISK', 'CLEAN'), 'DECLINE'),
])
@truth_table(make_lending_decision, "D5", [
    ("T", (900, 'STRETCHED', 'CLEAR', 'CLEAN'), 'REFER'),
    ("F", (0, 'AFFORDABLE', 'CLEAR', 'CLEAN'), 'DECLINE'),
])
class TestMakeLendingDecisionConditions(unittest.TestCase):
    pass


# US-32 calculate_max_loan_amount - 5 decision(s)
#   D1: annual_income < 0 or existing_unsecured_debt < 0   [c1 = annual_income < 0, c2 = existing_unsecured_debt < 0]
#   D2: risk_band == "VERY_POOR"   [c1 = risk_band == "VERY_POOR"]
#   D3: risk_band not in LOAN_MULTIPLIERS   [c1 = risk_band not in LOAN_MULTIPLIERS]
#   D4: limit < MIN_LOAN   [c1 = limit < MIN_LOAN]
#   D5: limit > MAX_LOAN   [c1 = limit > MAX_LOAN]
@truth_table(calculate_max_loan_amount, "D1", [
    ("TT", ('VERY_POOR', -1, -1), ValueError),
    ("TF", ('GOOD', -1, 0), ValueError),
    ("FT", ('GOOD', 0, -1), ValueError),
    ("FF", ('Z', 10, 0), ValueError),
])
@truth_table(calculate_max_loan_amount, "D2", [
    ("T", ('VERY_POOR', 0, 0), 0),
    ("F", ('Z', 10, 0), ValueError),
])
@truth_table(calculate_max_loan_amount, "D3", [
    ("T", ('Z', 10, 0), ValueError),
    ("F", ('GOOD', 0, 0), 0),
])
@truth_table(calculate_max_loan_amount, "D4", [
    ("T", ('GOOD', 0, 0), 0),
    ("F", ('FAIR', 3334, 0), 1000),
])
@truth_table(calculate_max_loan_amount, "D5", [
    ("T", ('GOOD', 200000, 0), 50000),
    ("F", ('FAIR', 3334, 0), 1000),
])
class TestCalculateMaxLoanAmountConditions(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
