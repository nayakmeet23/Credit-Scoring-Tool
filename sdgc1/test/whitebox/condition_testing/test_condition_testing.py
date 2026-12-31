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


# US-33 apply_manual_override - 6 decision(s)
#   D1: system_decision not in DECISIONS or override_decision not in DECISIONS   [c1 = system_decision not in DECISIONS, c2 = override_decision not in DECISIONS]
#   D2: underwriter_level < 1 or underwriter_level > 3   [c1 = underwriter_level < 1, c2 = underwriter_level > 3]
#   D3: not reason or len(reason.strip()) < 10   [c1 = not reason, c2 = len(reason.strip()) < 10]
#   D4: override_decision == system_decision   [c1 = override_decision == system_decision]
#   D5: system_decision == "DECLINE" and override_decision == "APPROVE" and underwriter_level < 3   [c1 = system_decision == "DECLINE", c2 = override_decision == "APPROVE", c3 = underwriter_level < 3]
#   D6: underwriter_level < 2   [c1 = underwriter_level < 2]
@truth_table(apply_manual_override, "D1", [
    ("TT", ('SOON', 'LATER', 0, ''), ValueError),
    ("TF", ('?', 'REFER', 2, 'Customer provided extra documents'), ValueError),
    ("FT", ('REFER', 'OTHER', 1, ''), ValueError),
    ("FF", ('REFER', 'REFER', 0, ''), ValueError),
])
@truth_table(apply_manual_override, "D2", [
    ("TF", ('REFER', 'REFER', 0, ''), ValueError),
    ("FT", ('REFER', 'REFER', 4, ''), ValueError),
    ("FF", ('REFER', 'REFER', 2, ''), ValueError),
], infeasible={
    "TT": "the two conditions contradict: underwriter_level < 1 and underwriter_level > 3 cannot both be true",
})
@truth_table(apply_manual_override, "D3", [
    ("TT", ('REFER', 'REFER', 2, ''), ValueError),
    ("FT", ('REFER', 'APPROVE', 2, 'ok'), ValueError),
    ("FF", ('REFER', 'APPROVE', 1, '0123456789'), PermissionError),
    ("T?", ('REFER', 'APPROVE', 3, None), ValueError),
], infeasible={
    "TF": "c1 True means reason is empty (or None); an empty reason has length 0 so c2 is True, and for None c2 cannot be evaluated",
})
@truth_table(apply_manual_override, "D4", [
    ("T", ('APPROVE', 'APPROVE', 1, 'Confirmed by phone call'), 'APPROVE'),
    ("F", ('REFER', 'APPROVE', 1, '0123456789'), PermissionError),
])
@truth_table(apply_manual_override, "D5", [
    ("TTT", ('DECLINE', 'APPROVE', 2, '0123456789'), PermissionError),
    ("TTF", ('DECLINE', 'APPROVE', 3, '0123456789'), 'APPROVE'),
    ("TFT", ('DECLINE', 'REFER', 1, 'Customer provided extra documents'), PermissionError),
    ("TFF", ('DECLINE', 'REFER', 3, 'Checked payslips and bank statements'), 'REFER'),
    ("FTT", ('REFER', 'APPROVE', 1, '0123456789'), PermissionError),
    ("FTF", ('REFER', 'APPROVE', 3, 'Checked payslips and bank statements'), 'APPROVE'),
    ("FFT", ('REFER', 'DECLINE', 1, 'Fraud markers on application'), PermissionError),
    ("FFF", ('APPROVE', 'DECLINE', 3, 'Customer provided extra documents'), 'DECLINE'),
])
@truth_table(apply_manual_override, "D6", [
    ("T", ('REFER', 'APPROVE', 1, '0123456789'), PermissionError),
    ("F", ('REFER', 'APPROVE', 2, '0123456789'), 'APPROVE'),
])
class TestApplyManualOverrideConditions(unittest.TestCase):
    pass


# US-34 generate_decline_reasons - 4 decision(s)
#   D1: score < 561   [c1 = score < 561]
#   D2: dti >= 0.45   [c1 = dti >= 0.45]
#   D3: default_category in ("RECENT", "SEVERE")   [c1 = default_category in ("RECENT", "SEVERE")]
#   D4: not reasons   [c1 = not reasons]
@truth_table(generate_decline_reasons, "D1", [
    ("T", (7, 0.33, 'CLEAN'), ['LOW_CREDIT_SCORE']),
    ("F", (561, 0.1, 'CLEAN'), ['POLICY_RULES']),
])
@truth_table(generate_decline_reasons, "D2", [
    ("T", (650, 0.5, 'CLEAN'), ['HIGH_DEBT_TO_INCOME']),
    ("F", (7, 0.33, 'CLEAN'), ['LOW_CREDIT_SCORE']),
])
@truth_table(generate_decline_reasons, "D3", [
    ("T", (450, 0.3, 'SEVERE'), ['LOW_CREDIT_SCORE', 'ADVERSE_CREDIT_HISTORY']),
    ("F", (7, 0.33, 'CLEAN'), ['LOW_CREDIT_SCORE']),
])
@truth_table(generate_decline_reasons, "D4", [
    ("T", (561, 0.1, 'CLEAN'), ['POLICY_RULES']),
    ("F", (7, 0.33, 'CLEAN'), ['LOW_CREDIT_SCORE']),
])
class TestGenerateDeclineReasonsConditions(unittest.TestCase):
    pass


# US-35 format_credit_report - 5 decision(s)
#   D1: not applicant_name   [c1 = not applicant_name]
#   D2: decision not in DECISIONS   [c1 = decision not in DECISIONS]
#   D3: decision == "APPROVE"   [c1 = decision == "APPROVE"]
#   D4: interest_rate is None   [c1 = interest_rate is None]
#   D5: decision == "REFER"   [c1 = decision == "REFER"]
@truth_table(format_credit_report, "D1", [
    ("T", ('', 0, 'B', 'REFER', None), ValueError),
    ("F", ('N', 1, 'X', '?', None), ValueError),
])
@truth_table(format_credit_report, "D2", [
    ("T", ('N', 1, 'X', '?', None), ValueError),
    ("F", ('Y', 0, 'B', 'REFER', 7.0), ('CREDIT ASSESSMENT REPORT\n'
         'Applicant: Y\n'
         'Score: 0 / 999 (B)\n'
         'Decision: REFERRED for manual underwriting')),
])
@truth_table(format_credit_report, "D3", [
    ("T", ('Z', 0, 'B', 'APPROVE', 9.9), ('CREDIT ASSESSMENT REPORT\n'
         'Applicant: Z\n'
         'Score: 0 / 999 (B)\n'
         'Decision: APPROVED at 9.9% APR')),
    ("F", ('Y', 0, 'B', 'REFER', 7.0), ('CREDIT ASSESSMENT REPORT\n'
         'Applicant: Y\n'
         'Score: 0 / 999 (B)\n'
         'Decision: REFERRED for manual underwriting')),
])
@truth_table(format_credit_report, "D4", [
    ("T", ('Z', 0, 'B', 'APPROVE', None), ValueError),
    ("F", ('Z', 0, 'B', 'APPROVE', 9.9), ('CREDIT ASSESSMENT REPORT\n'
         'Applicant: Z\n'
         'Score: 0 / 999 (B)\n'
         'Decision: APPROVED at 9.9% APR')),
])
@truth_table(format_credit_report, "D5", [
    ("T", ('Y', 0, 'B', 'REFER', 7.0), ('CREDIT ASSESSMENT REPORT\n'
         'Applicant: Y\n'
         'Score: 0 / 999 (B)\n'
         'Decision: REFERRED for manual underwriting')),
    ("F", ('Z', 0, 'B', 'DECLINE', None), 'CREDIT ASSESSMENT REPORT\nApplicant: Z\nScore: 0 / 999 (B)\nDecision: DECLINED'),
])
class TestFormatCreditReportConditions(unittest.TestCase):
    pass


# US-36 calculate_portfolio_statistics - 4 decision(s)
#   D1: not results   [c1 = not results]
#   D2: lowest is None or score < lowest   [c1 = lowest is None, c2 = score < lowest]
#   D3: highest is None or score > highest   [c1 = highest is None, c2 = score > highest]
#   D4: result["decision"] == "APPROVE"   [c1 = result["decision"] == "APPROVE"]
@truth_table(calculate_portfolio_statistics, "D1", [
    ("T", ([],), ValueError),
    ("F", ([{'score': 0, 'decision': 'DECLINE'}],), {'approval_rate': 0.0,
         'average_score': 0.0,
         'count': 1,
         'highest_score': 0,
         'lowest_score': 0}),
])
@truth_table(calculate_portfolio_statistics, "D2", [
    ("FT", ([{'score': 556, 'decision': 'DECLINE'}, {'score': 215, 'decision': 'REFER'}],), {'approval_rate': 0.0,
         'average_score': 385.5,
         'count': 2,
         'highest_score': 556,
         'lowest_score': 215}),
    ("FF", ([{'score': 49, 'decision': 'APPROVE'}, {'score': 995, 'decision': 'REFER'}],), {'approval_rate': 0.5,
         'average_score': 522.0,
         'count': 2,
         'highest_score': 995,
         'lowest_score': 49}),
    ("T?", ([{'score': 0, 'decision': 'DECLINE'}],), {'approval_rate': 0.0,
         'average_score': 0.0,
         'count': 1,
         'highest_score': 0,
         'lowest_score': 0}),
], infeasible={
    "TF": "c1 True only on the first result (lowest is None); score < None raises TypeError, so c2 has no value there - Python short-circuits it (seen as T?)",
    "TT": "c1 True only on the first result (lowest is None); score < None raises TypeError, so c2 has no value there - Python short-circuits it (seen as T?)",
})
@truth_table(calculate_portfolio_statistics, "D3", [
    ("FT", ([{'score': 49, 'decision': 'APPROVE'}, {'score': 995, 'decision': 'REFER'}],), {'approval_rate': 0.5,
         'average_score': 522.0,
         'count': 2,
         'highest_score': 995,
         'lowest_score': 49}),
    ("FF", ([{'score': 556, 'decision': 'DECLINE'}, {'score': 215, 'decision': 'REFER'}],), {'approval_rate': 0.0,
         'average_score': 385.5,
         'count': 2,
         'highest_score': 556,
         'lowest_score': 215}),
    ("T?", ([{'score': 0, 'decision': 'DECLINE'}],), {'approval_rate': 0.0,
         'average_score': 0.0,
         'count': 1,
         'highest_score': 0,
         'lowest_score': 0}),
], infeasible={
    "TF": "c1 True only on the first result (highest is None); score > None raises TypeError, so c2 has no value there - Python short-circuits it (seen as T?)",
    "TT": "c1 True only on the first result (highest is None); score > None raises TypeError, so c2 has no value there - Python short-circuits it (seen as T?)",
})
@truth_table(calculate_portfolio_statistics, "D4", [
    ("T", ([{'score': 880, 'decision': 'APPROVE'}],), {'approval_rate': 1.0,
         'average_score': 880.0,
         'count': 1,
         'highest_score': 880,
         'lowest_score': 880}),
    ("F", ([{'score': 0, 'decision': 'DECLINE'}],), {'approval_rate': 0.0,
         'average_score': 0.0,
         'count': 1,
         'highest_score': 0,
         'lowest_score': 0}),
])
class TestCalculatePortfolioStatisticsConditions(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
