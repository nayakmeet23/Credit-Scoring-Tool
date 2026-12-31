"""White-box testing - Statement Testing (statement coverage, Lab 10).
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Technique: the smallest set of inputs that executes every statement at
least once (100% statement coverage). Measured with coverage.py.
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


# US-19: S1 raise | S2 INVALID | S3 VERIFY (unemployed) | S4 VERIFY (low) | S5 VERIFY (self) | S6 VALID
@cases(validate_annual_income, [
    ("s1_unknown", (1, "X"), ValueError),
    ("s2_invalid", (-1, "EMPLOYED"), "INVALID"),
    ("s3_unemployed", (30000, "UNEMPLOYED"), "VERIFY"),
    ("s4_low", (10, "EMPLOYED"), "VERIFY"),
    ("s5_self_high", (200000, "SELF_EMPLOYED"), "VERIFY"),
    ("s6_valid", (30000, "EMPLOYED"), "VALID"),
])
class TestValidateAnnualIncome(unittest.TestCase):
    pass


# US-20: S1 raise | S2 taper | S3 basic tax | S4 higher tax | S5 additional tax
#        S6 NI none | S7 NI main | S8 NI upper + return
@cases(calculate_monthly_net_income, [
    ("s1_raise", (-1,), ValueError),
    ("s3_s6_basic_no_ni", (12000,), 1000.0),
    ("s3_s7_basic_main_ni", (30000,), 2093.3),
    ("s4_s8_higher", (60000,), 3779.78),
    ("s2_s5_s8_taper_additional", (150000,), 7607.2),
])
class TestMonthlyNetIncome(unittest.TestCase):
    pass


# US-21: S1 raise months | S2 raise type | S3 return retired | S4 +30 | S5 +15 | S6 -15
#        S7 -10 self-employed + return
@cases(score_employment_stability, [
    ("s1_months", ("PERMANENT", -1), ValueError),
    ("s2_type", ("X", 1), ValueError),
    ("s3_retired", ("RETIRED", 5), 70),
    ("s4_plus_30", ("PERMANENT", 36), 90),
    ("s5_plus_15", ("PERMANENT", 12), 75),
    ("s6_s7_minus_15_self", ("SELF_EMPLOYED", 1), 10),
])
class TestEmploymentStability(unittest.TestCase):
    pass


# US-22: S1 raise | S2 0.0 | S3 10.0 (no income) | S4 ratio + cap | S5 return ratio
@cases(calculate_debt_to_income_ratio, [
    ("s1_raise", (-1, -1), ValueError),
    ("s2_zero", (0, 0), 0.0),
    ("s3_no_income", (1, 0), 10.0),
    ("s4_cap", (11, 1), 10.0),
    ("s5_ratio", (1, 4), 0.25),
])
class TestDebtToIncomeRatio(unittest.TestCase):
    pass


# US-23: one statement per band
@cases(score_debt_to_income, [
    ("s1_raise", (-1,), ValueError),
    ("s2_100", (0.0,), 100),
    ("s3_75", (0.2,), 75),
    ("s4_45", (0.35,), 45),
    ("s5_20", (0.45,), 20),
    ("s6_0", (0.6,), 0),
])
class TestScoreDebtToIncome(unittest.TestCase):
    pass


# US-24: S1 raise amounts | S2 raise dependants | S3 living costs + discount + return
@cases(calculate_disposable_income, [
    ("s1_amounts", (-1, 0, 0, 0), ValueError),
    ("s2_dependants", (0, 0, 0, 20), ValueError),
    ("s3_discount_and_return", (5000, 1000, 0, 3), 2450),
])
class TestDisposableIncome(unittest.TestCase):
    pass


# US-25: S1 raise | S2 return 0 (no disposable) | S3 return 0 (small) | S4 return amount
@cases(calculate_max_affordable_payment, [
    ("s1_raise", (100, 60), ValueError),
    ("s2_none", (0, 0), 0.0),
    ("s3_small", (10, 0), 0.0),
    ("s4_amount", (100, 10), 90.0),
])
class TestMaxAffordablePayment(unittest.TestCase):
    pass


# US-26: S1 raise principal/term | S2 raise rate | S3 0% | S4 formula
@cases(calculate_monthly_repayment, [
    ("s1_principal", (0, 1, 1), ValueError),
    ("s2_rate", (100, -1, 1), ValueError),
    ("s3_zero_rate", (100, 0, 4), 25.0),
    ("s4_formula", (6000, 13.9, 36), 204.77),
])
class TestMonthlyRepayment(unittest.TestCase):
    pass


# US-27: S1 raise | S2 UNAFFORDABLE (DTI) | S3 AFFORDABLE | S4 STRETCHED | S5 UNAFFORDABLE
@cases(assess_affordability, [
    ("s1_raise", (0, 0, 0), ValueError),
    ("s2_dti", (1, 100, 0.6), "UNAFFORDABLE"),
    ("s3_affordable", (50, 100, 0.1), "AFFORDABLE"),
    ("s4_stretched", (90, 100, 0.1), "STRETCHED"),
    ("s5_too_much", (110, 100, 0.1), "UNAFFORDABLE"),
])
class TestAssessAffordability(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
