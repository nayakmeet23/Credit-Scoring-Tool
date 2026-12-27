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


if __name__ == "__main__":
    unittest.main()
