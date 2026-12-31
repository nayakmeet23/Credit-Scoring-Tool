"""White-box testing - Condition Testing (truth tables).
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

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

from credit_scoring.affordability import AffordabilityCalculator
assess_affordability = AffordabilityCalculator.assess_affordability
calculate_debt_to_income_ratio = AffordabilityCalculator.calculate_debt_to_income_ratio
calculate_disposable_income = AffordabilityCalculator.calculate_disposable_income
calculate_max_affordable_payment = AffordabilityCalculator.calculate_max_affordable_payment
calculate_monthly_net_income = AffordabilityCalculator.calculate_monthly_net_income
calculate_monthly_repayment = AffordabilityCalculator.calculate_monthly_repayment
score_debt_to_income = AffordabilityCalculator.score_debt_to_income
score_employment_stability = AffordabilityCalculator.score_employment_stability
validate_annual_income = AffordabilityCalculator.validate_annual_income
from test_support.truth_table import truth_table


# US-19 validate_annual_income - 5 decision(s)
#   D1: employment_status not in EMPLOYMENT_STATUSES   [c1 = employment_status not in EMPLOYMENT_STATUSES]
#   D2: annual_income < 0 or annual_income > MAX_ANNUAL_INCOME   [c1 = annual_income < 0, c2 = annual_income > MAX_ANNUAL_INCOME]
#   D3: employment_status == "UNEMPLOYED" and annual_income > 20000   [c1 = employment_status == "UNEMPLOYED", c2 = annual_income > 20000]
#   D4: employment_status in ("EMPLOYED", "SELF_EMPLOYED") and annual_income < 1000   [c1 = employment_status in ("EMPLOYED", "SELF_EMPLOYED"), c2 = annual_income < 1000]
#   D5: employment_status == "SELF_EMPLOYED" and annual_income > 150000   [c1 = employment_status == "SELF_EMPLOYED", c2 = annual_income > 150000]
@truth_table(validate_annual_income, "D1", [
    ("T", (1, 'X'), ValueError),
    ("F", (0, 'STUDENT'), 'VALID'),
])
@truth_table(validate_annual_income, "D2", [
    ("TF", (-1, 'STUDENT'), 'INVALID'),
    ("FT", (20000000, 'RETIRED'), 'INVALID'),
    ("FF", (0, 'STUDENT'), 'VALID'),
], infeasible={
    "TT": "the two conditions contradict: annual_income < 0 and annual_income > 1000000 cannot both be true",
})
@truth_table(validate_annual_income, "D3", [
    ("TT", (20001, 'UNEMPLOYED'), 'VERIFY'),
    ("TF", (408, 'UNEMPLOYED'), 'VALID'),
    ("FT", (65633, 'STUDENT'), 'VALID'),
    ("FF", (0, 'STUDENT'), 'VALID'),
])
@truth_table(validate_annual_income, "D4", [
    ("TT", (10, 'EMPLOYED'), 'VERIFY'),
    ("TF", (1000, 'EMPLOYED'), 'VALID'),
    ("FT", (0, 'STUDENT'), 'VALID'),
    ("FF", (1203, 'RETIRED'), 'VALID'),
])
@truth_table(validate_annual_income, "D5", [
    ("TT", (150001, 'SELF_EMPLOYED'), 'VERIFY'),
    ("TF", (1024, 'SELF_EMPLOYED'), 'VALID'),
    ("FT", (160000, 'STUDENT'), 'VALID'),
    ("FF", (0, 'STUDENT'), 'VALID'),
])
class TestValidateAnnualIncomeConditions(unittest.TestCase):
    pass


# US-20 calculate_monthly_net_income - 6 decision(s)
#   D1: annual_gross < 0   [c1 = annual_gross < 0]
#   D2: annual_gross > TAPER_THRESHOLD   [c1 = annual_gross > TAPER_THRESHOLD]
#   D3: taxable <= BASIC_BAND   [c1 = taxable <= BASIC_BAND]
#   D4: taxable <= ADDITIONAL_RATE_THRESHOLD   [c1 = taxable <= ADDITIONAL_RATE_THRESHOLD]
#   D5: annual_gross <= NI_LOWER   [c1 = annual_gross <= NI_LOWER]
#   D6: annual_gross <= NI_UPPER   [c1 = annual_gross <= NI_UPPER]
@truth_table(calculate_monthly_net_income, "D1", [
    ("T", (-1,), ValueError),
    ("F", (0,), 0.0),
])
@truth_table(calculate_monthly_net_income, "D2", [
    ("T", (100001,), 5713.15),
    ("F", (0,), 0.0),
])
@truth_table(calculate_monthly_net_income, "D3", [
    ("T", (0,), 0.0),
    ("F", (50271,), 3309.55),
])
@truth_table(calculate_monthly_net_income, "D4", [
    ("T", (50271,), 3309.55),
    ("F", (125141,), 6509.26),
])
@truth_table(calculate_monthly_net_income, "D5", [
    ("T", (0,), 0.0),
    ("F", (12571,), 1047.56),
])
@truth_table(calculate_monthly_net_income, "D6", [
    ("T", (12571,), 1047.56),
    ("F", (50271,), 3309.55),
])
class TestCalculateMonthlyNetIncomeConditions(unittest.TestCase):
    pass


# US-21 score_employment_stability - 7 decision(s)
#   D1: months_in_role < 0   [c1 = months_in_role < 0]
#   D2: employment_type not in EMPLOYMENT_BASE_POINTS   [c1 = employment_type not in EMPLOYMENT_BASE_POINTS]
#   D3: employment_type == "RETIRED"   [c1 = employment_type == "RETIRED"]
#   D4: months_in_role >= 36   [c1 = months_in_role >= 36]
#   D5: months_in_role >= 12   [c1 = months_in_role >= 12]
#   D6: months_in_role < 3   [c1 = months_in_role < 3]
#   D7: employment_type == "SELF_EMPLOYED" and months_in_role < 24   [c1 = employment_type == "SELF_EMPLOYED", c2 = months_in_role < 24]
@truth_table(score_employment_stability, "D1", [
    ("T", ('CARER', -1), ValueError),
    ("F", ('X', 1), ValueError),
])
@truth_table(score_employment_stability, "D2", [
    ("T", ('X', 1), ValueError),
    ("F", ('RETIRED', 0), 70),
])
@truth_table(score_employment_stability, "D3", [
    ("T", ('RETIRED', 0), 70),
    ("F", ('CONTRACT', 0), 25),
])
@truth_table(score_employment_stability, "D4", [
    ("T", ('CONTRACT', 36), 70),
    ("F", ('CONTRACT', 0), 25),
])
@truth_table(score_employment_stability, "D5", [
    ("T", ('CONTRACT', 12), 55),
    ("F", ('CONTRACT', 0), 25),
])
@truth_table(score_employment_stability, "D6", [
    ("T", ('CONTRACT', 0), 25),
    ("F", ('CONTRACT', 3), 40),
])
@truth_table(score_employment_stability, "D7", [
    ("TT", ('SELF_EMPLOYED', 2), 10),
    ("TF", ('SELF_EMPLOYED', 24), 50),
    ("FT", ('CONTRACT', 0), 25),
    ("FF", ('CONTRACT', 35), 55),
])
class TestScoreEmploymentStabilityConditions(unittest.TestCase):
    pass


# US-22 calculate_debt_to_income_ratio - 4 decision(s)
#   D1: monthly_debt_payments < 0 or gross_monthly_income < 0   [c1 = monthly_debt_payments < 0, c2 = gross_monthly_income < 0]
#   D2: gross_monthly_income == 0   [c1 = gross_monthly_income == 0]
#   D3: monthly_debt_payments == 0   [c1 = monthly_debt_payments == 0]
#   D4: ratio > MAX_DTI   [c1 = ratio > MAX_DTI]
@truth_table(calculate_debt_to_income_ratio, "D1", [
    ("TT", (-1, -1), ValueError),
    ("TF", (-1, 0), ValueError),
    ("FT", (0, -1), ValueError),
    ("FF", (0, 0), 0.0),
])
@truth_table(calculate_debt_to_income_ratio, "D2", [
    ("T", (0, 0), 0.0),
    ("F", (0, 1), 0.0),
])
@truth_table(calculate_debt_to_income_ratio, "D3", [
    ("T", (0, 0), 0.0),
    ("F", (1, 0), 10.0),
])
@truth_table(calculate_debt_to_income_ratio, "D4", [
    ("T", (11, 1), 10.0),
    ("F", (0, 1), 0.0),
])
class TestCalculateDebtToIncomeRatioConditions(unittest.TestCase):
    pass


# US-23 score_debt_to_income - 5 decision(s)
#   D1: dti < 0   [c1 = dti < 0]
#   D2: dti < 0.20   [c1 = dti < 0.20]
#   D3: dti < 0.35   [c1 = dti < 0.35]
#   D4: dti < 0.45   [c1 = dti < 0.45]
#   D5: dti < 0.60   [c1 = dti < 0.60]
@truth_table(score_debt_to_income, "D1", [
    ("T", (-1,), ValueError),
    ("F", (0,), 100),
])
@truth_table(score_debt_to_income, "D2", [
    ("T", (0,), 100),
    ("F", (3,), 0),
])
@truth_table(score_debt_to_income, "D3", [
    ("T", (0.2,), 75),
    ("F", (3,), 0),
])
@truth_table(score_debt_to_income, "D4", [
    ("T", (0.4,), 45),
    ("F", (3,), 0),
])
@truth_table(score_debt_to_income, "D5", [
    ("T", (0.5,), 20),
    ("F", (3,), 0),
])
class TestScoreDebtToIncomeConditions(unittest.TestCase):
    pass


# US-24 calculate_disposable_income - 3 decision(s)
#   D1: net_monthly_income < 0 or housing_cost < 0 or monthly_debt_payments < 0   [c1 = net_monthly_income < 0, c2 = housing_cost < 0, c3 = monthly_debt_payments < 0]
#   D2: dependants < 0 or dependants > MAX_DEPENDANTS   [c1 = dependants < 0, c2 = dependants > MAX_DEPENDANTS]
#   D3: child < 2   [c1 = child < 2]
@truth_table(calculate_disposable_income, "D1", [
    ("TTT", (-2600, -800, -150, -1), ValueError),
    ("TFF", (-1, 0, 0, 0), ValueError),
    ("FTT", (2600, -800, -150, -1), ValueError),
    ("FTF", (0, -1, 0, 0), ValueError),
    ("FFT", (0, 0, -1, 0), ValueError),
    ("FFF", (0, 0, 0, 0), -750),
    ("TTF", (-1, -1, 0, 0), ValueError),
    ("TFT", (-1, 0, -1, 0), ValueError),
])
@truth_table(calculate_disposable_income, "D2", [
    ("TF", (0, 0, 0, -1), ValueError),
    ("FT", (0, 0, 0, 11), ValueError),
    ("FF", (0, 0, 0, 0), -750),
], infeasible={
    "TT": "the two conditions contradict: dependants < 0 and dependants > 10 cannot both be true",
})
@truth_table(calculate_disposable_income, "D3", [
    ("T", (3000, 0, 0, 2), 1650),
    ("F", (3000, 0, 0, 3), 1450),
])
class TestCalculateDisposableIncomeConditions(unittest.TestCase):
    pass


# US-25 calculate_max_affordable_payment - 3 decision(s)
#   D1: buffer_percent < 0 or buffer_percent > 50   [c1 = buffer_percent < 0, c2 = buffer_percent > 50]
#   D2: disposable_income <= 0   [c1 = disposable_income <= 0]
#   D3: affordable < MIN_LENDABLE_PAYMENT   [c1 = affordable < MIN_LENDABLE_PAYMENT]
@truth_table(calculate_max_affordable_payment, "D1", [
    ("TF", (500, -1), ValueError),
    ("FT", (500, 51), ValueError),
    ("FF", (0, 0), 0.0),
], infeasible={
    "TT": "the two conditions contradict: buffer_percent < 0 and buffer_percent > 50 cannot both be true",
})
@truth_table(calculate_max_affordable_payment, "D2", [
    ("T", (0, 0), 0.0),
    ("F", (25, 0), 25.0),
])
@truth_table(calculate_max_affordable_payment, "D3", [
    ("T", (20, 0), 0.0),
    ("F", (25, 0), 25.0),
])
class TestCalculateMaxAffordablePaymentConditions(unittest.TestCase):
    pass


# US-26 calculate_monthly_repayment - 3 decision(s)
#   D1: principal <= 0 or term_months <= 0   [c1 = principal <= 0, c2 = term_months <= 0]
#   D2: annual_rate_percent < 0 or annual_rate_percent > 100   [c1 = annual_rate_percent < 0, c2 = annual_rate_percent > 100]
#   D3: annual_rate_percent == 0   [c1 = annual_rate_percent == 0]
@truth_table(calculate_monthly_repayment, "D1", [
    ("TT", (0, -2, 0), ValueError),
    ("TF", (0, 1, 1), ValueError),
    ("FT", (1000, 5, 0), ValueError),
    ("FF", (1, 10, 1), 1.01),
])
@truth_table(calculate_monthly_repayment, "D2", [
    ("TF", (100, -1, 1), ValueError),
    ("FT", (5000, 250, 60), ValueError),
    ("FF", (1, 10, 1), 1.01),
], infeasible={
    "TT": "the two conditions contradict: annual_rate_percent < 0 and annual_rate_percent > 100 cannot both be true",
})
@truth_table(calculate_monthly_repayment, "D3", [
    ("T", (900, 0, 9), 100.0),
    ("F", (1, 10, 1), 1.01),
])
class TestCalculateMonthlyRepaymentConditions(unittest.TestCase):
    pass


# US-27 assess_affordability - 4 decision(s)
#   D1: requested_payment <= 0 or max_affordable_payment < 0 or dti < 0   [c1 = requested_payment <= 0, c2 = max_affordable_payment < 0, c3 = dti < 0]
#   D2: dti >= 0.60   [c1 = dti >= 0.60]
#   D3: requested_payment <= max_affordable_payment * 0.8 and dti < 0.35   [c1 = requested_payment <= max_affordable_payment * 0.8, c2 = dti < 0.35]
#   D4: requested_payment <= max_affordable_payment   [c1 = requested_payment <= max_affordable_payment]
@truth_table(assess_affordability, "D1", [
    ("TTT", (-420, -400, -0.75), ValueError),
    ("TFF", (0, 0, 0), ValueError),
    ("FTT", (420, -400, -0.75), ValueError),
    ("FTF", (1, -1, 0.1), ValueError),
    ("FFT", (1, 10, -0.1), ValueError),
    ("FFF", (1, 0, 0.1), 'UNAFFORDABLE'),
    ("TTF", (0, -1, 0.2), ValueError),
    ("TFT", (0, 100, -0.1), ValueError),
])
@truth_table(assess_affordability, "D2", [
    ("T", (1, 10, 0.6), 'UNAFFORDABLE'),
    ("F", (1, 0, 0.1), 'UNAFFORDABLE'),
])
@truth_table(assess_affordability, "D3", [
    ("TT", (8, 10, 0.34), 'AFFORDABLE'),
    ("TF", (8, 10, 0.35), 'STRETCHED'),
    ("FT", (1, 0, 0.1), 'UNAFFORDABLE'),
    ("FF", (778, 8, 0.43), 'UNAFFORDABLE'),
])
@truth_table(assess_affordability, "D4", [
    ("T", (9, 10, 0.1), 'STRETCHED'),
    ("F", (1, 0, 0.1), 'UNAFFORDABLE'),
])
class TestAssessAffordabilityConditions(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
