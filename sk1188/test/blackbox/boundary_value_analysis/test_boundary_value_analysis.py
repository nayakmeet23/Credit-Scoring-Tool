"""Black-box testing - Boundary Value Analysis (BVA).
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Technique: for every boundary in the specification we test just below, on
and just above it. Tax boundaries: 12,570 (allowance / NI start), 50,270
(basic rate / NI upper), 100,000 (taper start), 125,140 (additional rate).
Tool: Python unittest (run with coverage.py).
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
from test_support.cases import cases


# US-19 boundaries: 0, 1,000, 20,000, 150,000, 10,000,000
@cases(validate_annual_income, [
    ("income_minus_1", (-1, "STUDENT"), "INVALID"),
    ("income_0", (0, "STUDENT"), "VALID"),
    ("employed_999", (999, "EMPLOYED"), "VERIFY"),
    ("employed_1000", (1000, "EMPLOYED"), "VALID"),
    ("unemployed_20000", (20000, "UNEMPLOYED"), "VALID"),
    ("unemployed_20001", (20001, "UNEMPLOYED"), "VERIFY"),
    ("self_150000", (150000, "SELF_EMPLOYED"), "VALID"),
    ("self_150001", (150001, "SELF_EMPLOYED"), "VERIFY"),
    ("max_10000000", (10000000, "EMPLOYED"), "VALID"),
    ("max_10000001", (10000001, "EMPLOYED"), "INVALID"),
])
class TestValidateAnnualIncome(unittest.TestCase):
    pass


# US-20 boundaries of the tax and NI bands
@cases(calculate_monthly_net_income, [
    ("gross_minus_1", (-1,), ValueError),
    ("gross_0", (0,), 0.0),
    ("gross_12570", (12570,), 1047.5),
    ("gross_12571", (12571,), 1047.56),
    ("gross_50270", (50270,), 3309.5),
    ("gross_50271", (50271,), 3309.55),
    ("gross_100000", (100000,), 5713.12),
    ("gross_100001", (100001,), 5713.15),
    ("gross_125140", (125140,), 6509.22),
    ("gross_125141", (125141,), 6509.26),
])
class TestMonthlyNetIncome(unittest.TestCase):
    pass


# US-21 boundaries: months 0, 3, 12, 24, 36
@cases(score_employment_stability, [
    ("months_minus_1", ("CONTRACT", -1), ValueError),
    ("months_0", ("CONTRACT", 0), 25),
    ("months_2", ("CONTRACT", 2), 25),
    ("months_3", ("CONTRACT", 3), 40),
    ("months_11", ("CONTRACT", 11), 40),
    ("months_12", ("CONTRACT", 12), 55),
    ("months_35", ("CONTRACT", 35), 55),
    ("months_36", ("CONTRACT", 36), 70),
    ("self_23", ("SELF_EMPLOYED", 23), 40),
    ("self_24", ("SELF_EMPLOYED", 24), 50),
])
class TestEmploymentStability(unittest.TestCase):
    pass


# US-22 boundaries: income 0, ratio 10
@cases(calculate_debt_to_income_ratio, [
    ("income_0_debt_0", (0, 0), 0.0),
    ("income_0_debt_1", (1, 0), 10.0),
    ("income_1_debt_0", (0, 1), 0.0),
    ("ratio_9_99", (999, 100), 9.99),
    ("ratio_10", (1000, 100), 10.0),
    ("ratio_10_01", (1001, 100), 10.0),
    ("debt_minus_1", (-1, 0), ValueError),
])
class TestDebtToIncomeRatio(unittest.TestCase):
    pass


# US-23 boundaries: 0, 0.20, 0.35, 0.45, 0.60 (lower edges belong to the next band)
@cases(score_debt_to_income, [
    ("minus_0_01", (-0.01,), ValueError),
    ("dti_0", (0,), 100),
    ("dti_0_19", (0.19,), 100),
    ("dti_0_20", (0.20,), 75),
    ("dti_0_34", (0.34,), 75),
    ("dti_0_35", (0.35,), 45),
    ("dti_0_44", (0.44,), 45),
    ("dti_0_45", (0.45,), 20),
    ("dti_0_59", (0.59,), 20),
    ("dti_0_60", (0.60,), 0),
])
class TestScoreDebtToIncome(unittest.TestCase):
    pass


# US-24 boundaries: dependants 0/2/3/10/11, result 0
@cases(calculate_disposable_income, [
    ("dependants_minus_1", (3000, 0, 0, -1), ValueError),
    ("dependants_0", (3000, 0, 0, 0), 2250),
    ("dependants_2", (3000, 0, 0, 2), 1650),
    ("dependants_3", (3000, 0, 0, 3), 1450),
    ("dependants_10", (3000, 0, 0, 10), 50),
    ("dependants_11", (3000, 0, 0, 11), ValueError),
    ("result_exactly_0", (1750, 500, 500, 0), 0),
    ("net_0", (0, 0, 0, 0), -750),
])
class TestDisposableIncome(unittest.TestCase):
    pass


# US-25 boundaries: buffer 0/50, disposable 0, result 25
@cases(calculate_max_affordable_payment, [
    ("buffer_minus_1", (500, -1), ValueError),
    ("buffer_0", (500, 0), 500.0),
    ("buffer_50", (500, 50), 250.0),
    ("buffer_51", (500, 51), ValueError),
    ("disposable_0", (0, 10), 0.0),
    ("disposable_0_01", (0.01, 0), 0.0),
    ("result_24_99", (24.99, 0), 0.0),
    ("result_25", (25, 0), 25.0),
    ("result_25_01", (25.01, 0), 25.01),
])
class TestMaxAffordablePayment(unittest.TestCase):
    pass


# US-26 boundaries: principal 0/1, term 0/1, rate 0/0.1/100/100.1
@cases(calculate_monthly_repayment, [
    ("principal_0", (0, 10, 12), ValueError),
    ("principal_1_term_1", (1, 10, 1), 1.01),
    ("term_0", (1000, 10, 0), ValueError),
    ("rate_minus_0_1", (1000, -0.1, 12), ValueError),
    ("rate_0", (1200, 0, 12), 100.0),
    ("rate_0_1", (1000, 0.1, 12), 83.38),
    ("rate_99_9", (1000, 99.9, 12), 134.94),
    ("rate_100", (1000, 100, 12), 135.0),
    ("rate_100_1", (1000, 100.1, 12), ValueError),
])
class TestMonthlyRepayment(unittest.TestCase):
    pass


# US-27 boundaries: payment = 80% of max, payment = max, DTI 0.35 and 0.60
@cases(assess_affordability, [
    ("payment_0", (0, 500, 0.1), ValueError),
    ("payment_80_percent", (400, 500, 0.1), "AFFORDABLE"),
    ("payment_80_percent_plus_1", (401, 500, 0.1), "STRETCHED"),
    ("payment_equals_max", (500, 500, 0.1), "STRETCHED"),
    ("payment_max_plus_1", (501, 500, 0.1), "UNAFFORDABLE"),
    ("dti_0_3499", (100, 500, 0.3499), "AFFORDABLE"),
    ("dti_0_35", (100, 500, 0.35), "STRETCHED"),
    ("dti_0_5999", (100, 500, 0.5999), "STRETCHED"),
    ("dti_0_60", (100, 500, 0.60), "UNAFFORDABLE"),
    ("max_0", (1, 0, 0.1), "UNAFFORDABLE"),
])
class TestAssessAffordability(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
