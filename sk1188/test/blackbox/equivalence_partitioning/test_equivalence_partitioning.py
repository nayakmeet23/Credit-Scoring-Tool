"""Black-box testing - Equivalence Partitioning (EP).
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Technique: each input domain is split into equivalence classes (ECs) that
the specification treats the same way; one representative value is tested
per valid (V) and invalid (I) class. Expected values for tax/NI were worked
out by hand from the UK 2026/27 bands in the specification.
Tool: Python unittest (run with coverage.py for coverage).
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


# US-19 validate_annual_income(income, status)
# EC1 normal income for status | EC2 unemployed > 20,000 | EC3 employed < 1,000
# EC4 self-employed < 1,000 | EC5 self-employed > 150,000 | EC6 student/retired any income
# EC7 negative income | EC8 above 10m | EC9 unknown status (I)
@cases(validate_annual_income, [
    ("ec1_employed_normal", (30000, "EMPLOYED"), "VALID"),
    ("ec1_unemployed_benefits", (5000, "UNEMPLOYED"), "VALID"),
    ("ec2_unemployed_high", (25000, "UNEMPLOYED"), "VERIFY"),
    ("ec3_employed_tiny", (500, "EMPLOYED"), "VERIFY"),
    ("ec4_self_employed_tiny", (500, "SELF_EMPLOYED"), "VERIFY"),
    ("ec5_self_employed_huge", (200000, "SELF_EMPLOYED"), "VERIFY"),
    ("ec6_student_low", (500, "STUDENT"), "VALID"),
    ("ec6_retired", (18000, "RETIRED"), "VALID"),
    ("ec7_negative", (-1, "EMPLOYED"), "INVALID"),
    ("ec8_above_limit", (20000000, "RETIRED"), "INVALID"),
    ("ec9_unknown_status", (1000, "PIRATE"), ValueError),
])
class TestValidateAnnualIncome(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
