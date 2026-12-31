"""White-box testing - Branch Testing (branch / decision coverage, Lab 10).
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Technique: every decision takes both True and False at least once;
decisions are numbered D1, D2, ... in source order. Measured with
coverage.py --branch.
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


# US-19: D1 unknown status | D2 out of range | D3 unemployed high | D4 low income | D5 self high
@cases(validate_annual_income, [
    ("d1T", (100, "NONE"), ValueError),
    ("d1F_d2T", (10000001, "STUDENT"), "INVALID"),
    ("d2F_d3T", (25000, "UNEMPLOYED"), "VERIFY"),
    ("d3F_d4T", (900, "SELF_EMPLOYED"), "VERIFY"),
    ("d4F_d5T", (160000, "SELF_EMPLOYED"), "VERIFY"),
    ("d5F", (40000, "SELF_EMPLOYED"), "VALID"),
])
class TestValidateAnnualIncome(unittest.TestCase):
    pass


# US-20: D1 negative | D2 taper | D3 basic band | D4 higher band | D5 NI none | D6 NI main
@cases(calculate_monthly_net_income, [
    ("d1T", (-5,), ValueError),
    ("d2F_d3T_d5T", (6000,), 500.0),
    ("d3T_d5F_d6T", (40000,), 2693.3),
    ("d3F_d4T_d6F", (80000,), 4746.45),
    ("d2T_d4F", (130000,), 6723.87),
])
class TestMonthlyNetIncome(unittest.TestCase):
    pass


# US-21: D1 negative | D2 unknown | D3 retired | D4 >= 36 | D5 >= 12 | D6 < 3 | D7 self & < 24
@cases(score_employment_stability, [
    ("d1T", ("RETIRED", -1), ValueError),
    ("d1F_d2T", ("APPRENTICE", 3), ValueError),
    ("d2F_d3T", ("RETIRED", 3), 70),
    ("d3F_d4T_d7F", ("TEMPORARY", 40), 50),
    ("d4F_d5T_d7T", ("SELF_EMPLOYED", 20), 40),
    ("d5F_d6T", ("TEMPORARY", 0), 5),
    ("d6F", ("TEMPORARY", 6), 20),
])
class TestEmploymentStability(unittest.TestCase):
    pass


# US-22: D1 negative | D2 income == 0 | D3 debt == 0 | D4 ratio > 10
@cases(calculate_debt_to_income_ratio, [
    ("d1T", (-5, 10), ValueError),
    ("d2T_d3T", (0, 0), 0.0),
    ("d2T_d3F", (5, 0), 10.0),
    ("d2F_d4T", (500, 10), 10.0),
    ("d2F_d4F", (300, 1000), 0.3),
])
class TestDebtToIncomeRatio(unittest.TestCase):
    pass


# US-23: D1..D5 one decision per band
@cases(score_debt_to_income, [
    ("d1T", (-0.5,), ValueError),
    ("d2T", (0.05,), 100),
    ("d2F_d3T", (0.3,), 75),
    ("d3F_d4T", (0.4,), 45),
    ("d4F_d5T", (0.5,), 20),
    ("d5F", (0.8,), 0),
])
class TestScoreDebtToIncome(unittest.TestCase):
    pass


# US-24: D1 negative amounts | D2 dependants out of range | D3 3+ dependants
@cases(calculate_disposable_income, [
    ("d1T", (100, 100, -100, 0), ValueError),
    ("d1F_d2T", (100, 100, 100, -2), ValueError),
    ("d2F_d3T", (3000, 500, 100, 6), 250),
    ("d2F_d3F", (3000, 500, 100, 1), 1350),
])
class TestDisposableIncome(unittest.TestCase):
    pass


# US-25: D1 buffer out of range | D2 disposable <= 0 | D3 result < 25
@cases(calculate_max_affordable_payment, [
    ("d1T", (100, -5), ValueError),
    ("d1F_d2T", (-1, 5), 0.0),
    ("d2F_d3T", (20, 5), 0.0),
    ("d2F_d3F", (200, 5), 190.0),
])
class TestMaxAffordablePayment(unittest.TestCase):
    pass


# US-26: D1 principal/term | D2 rate range | D3 zero rate
@cases(calculate_monthly_repayment, [
    ("d1T", (1000, 5, -1), ValueError),
    ("d1F_d2T", (1000, 150, 12), ValueError),
    ("d2F_d3T", (1000, 0, 10), 100.0),
    ("d2F_d3F", (10000, 5.9, 48), 234.39),
])
class TestMonthlyRepayment(unittest.TestCase):
    pass


# US-27: D1 invalid | D2 DTI >= 60% | D3 comfortable | D4 within max
@cases(assess_affordability, [
    ("d1T", (100, 100, -1), ValueError),
    ("d1F_d2T", (100, 100, 0.7), "UNAFFORDABLE"),
    ("d2F_d3T", (70, 100, 0.2), "AFFORDABLE"),
    ("d3F_d4T", (95, 100, 0.2), "STRETCHED"),
    ("d3F_d4F", (105, 100, 0.2), "UNAFFORDABLE"),
])
class TestAssessAffordability(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
