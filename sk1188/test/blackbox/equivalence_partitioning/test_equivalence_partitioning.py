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


# US-20 calculate_monthly_net_income(annual_gross)
# EC1 below personal allowance | EC2 basic-rate taxpayer | EC3 higher-rate, no taper
# EC4 higher-rate with allowance taper (100k-125,140) | EC5 additional rate | EC6 negative (I)
@cases(calculate_monthly_net_income, [
    ("ec1_below_allowance", (10000,), 833.33),
    ("ec2_basic_rate", (30000,), 2093.3),
    ("ec3_higher_rate", (60000,), 3779.78),
    ("ec4_tapered_allowance", (110000,), 6029.78),
    ("ec5_additional_rate", (150000,), 7607.2),
    ("ec6_negative", (-100,), ValueError),
])
class TestMonthlyNetIncome(unittest.TestCase):
    pass


# US-21 score_employment_stability(type, months)
# type: EC1 PERMANENT | EC2 CONTRACT | EC3 SELF_EMPLOYED | EC4 TEMPORARY | EC5 RETIRED
#       EC6 unknown (I)
# months: EC7 36+ | EC8 12-35 | EC9 3-11 | EC10 under 3 | EC11 negative (I)
@cases(score_employment_stability, [
    ("ec1_ec7_permanent_long", ("PERMANENT", 48), 90),
    ("ec2_ec8_contract_medium", ("CONTRACT", 24), 55),
    ("ec3_ec8_self_employed_new_business", ("SELF_EMPLOYED", 12), 40),
    ("ec4_ec10_temporary_new", ("TEMPORARY", 1), 5),
    ("ec5_retired", ("RETIRED", 0), 70),
    ("ec1_ec9_permanent_short", ("PERMANENT", 6), 60),
    ("ec6_unknown_type", ("INTERN", 6), ValueError),
    ("ec11_negative_months", ("PERMANENT", -1), ValueError),
])
class TestEmploymentStability(unittest.TestCase):
    pass


# US-22 calculate_debt_to_income_ratio(debts, income)
# EC1 normal | EC2 no income no debt | EC3 debt with no income | EC4 ratio over 10
# EC5 negative debt (I) | EC6 negative income (I)
@cases(calculate_debt_to_income_ratio, [
    ("ec1_normal", (500, 2500), 0.2),
    ("ec2_nothing", (0, 0), 0.0),
    ("ec3_debt_no_income", (100, 0), 10.0),
    ("ec4_capped", (30000, 2000), 10.0),
    ("ec5_negative_debt", (-1, 100), ValueError),
    ("ec6_negative_income", (1, -100), ValueError),
])
class TestDebtToIncomeRatio(unittest.TestCase):
    pass


# US-23 score_debt_to_income(dti)
# EC1 < 20% | EC2 20-35% | EC3 35-45% | EC4 45-60% | EC5 60%+ | EC6 negative (I)
@cases(score_debt_to_income, [
    ("ec1_low", (0.1,), 100),
    ("ec2_moderate", (0.3,), 75),
    ("ec3_high", (0.4,), 45),
    ("ec4_very_high", (0.5,), 20),
    ("ec5_extreme", (0.9,), 0),
    ("ec6_negative", (-0.2,), ValueError),
])
class TestScoreDebtToIncome(unittest.TestCase):
    pass


# US-24 calculate_disposable_income(net, housing, debts, dependants)
# EC1 positive result, no dependants | EC2 1-2 dependants | EC3 3+ dependants (discount)
# EC4 negative result | EC5 negative amount (I) | EC6 dependants out of 0-10 (I)
@cases(calculate_disposable_income, [
    ("ec1_single", (2500, 800, 200, 0), 750),
    ("ec2_two_dependants", (2500, 800, 200, 2), 150),
    ("ec3_three_dependants", (3500, 900, 100, 3), 950),
    ("ec4_shortfall", (1500, 900, 300, 1), -750),
    ("ec5_negative_net", (-1, 0, 0, 0), ValueError),
    ("ec5_negative_housing", (1000, -1, 0, 0), ValueError),
    ("ec5_negative_debts", (1000, 0, -1, 0), ValueError),
    ("ec6_negative_dependants", (1000, 0, 0, -1), ValueError),
    ("ec6_too_many_dependants", (1000, 0, 0, 11), ValueError),
])
class TestDisposableIncome(unittest.TestCase):
    pass


# US-25 calculate_max_affordable_payment(disposable, buffer)
# EC1 normal | EC2 disposable <= 0 | EC3 result under 25 | EC4 buffer out of 0-50 (I)
@cases(calculate_max_affordable_payment, [
    ("ec1_normal", (1000, 20), 800.0),
    ("ec2_no_disposable", (-100, 20), 0.0),
    ("ec3_too_small", (30, 20), 0.0),
    ("ec4_buffer_negative", (1000, -1), ValueError),
    ("ec4_buffer_above_50", (1000, 51), ValueError),
])
class TestMaxAffordablePayment(unittest.TestCase):
    pass


# US-26 calculate_monthly_repayment(principal, rate, term)
# EC1 interest-bearing loan | EC2 0% loan | EC3 principal <= 0 (I) | EC4 term <= 0 (I)
# EC5 rate negative (I) | EC6 rate above 100 (I)
@cases(calculate_monthly_repayment, [
    ("ec1_interest", (10000, 5.9, 48), 234.39),
    ("ec2_zero_rate", (12000, 0, 24), 500.0),
    ("ec3_zero_principal", (0, 5.9, 48), ValueError),
    ("ec4_zero_term", (10000, 5.9, 0), ValueError),
    ("ec5_negative_rate", (10000, -1, 48), ValueError),
    ("ec6_rate_above_100", (10000, 101, 48), ValueError),
])
class TestMonthlyRepayment(unittest.TestCase):
    pass


# US-27 assess_affordability(requested, max_affordable, dti)
# EC1 comfortable (<= 80% of max, DTI < 35%) | EC2 within max but > 80% | EC3 within 80%
# but DTI 35-60% | EC4 above max | EC5 DTI 60%+ | EC6 invalid input (I)
@cases(assess_affordability, [
    ("ec1_affordable", (200, 500, 0.2), "AFFORDABLE"),
    ("ec2_stretched_payment", (450, 500, 0.2), "STRETCHED"),
    ("ec3_stretched_dti", (200, 500, 0.4), "STRETCHED"),
    ("ec4_above_max", (600, 500, 0.2), "UNAFFORDABLE"),
    ("ec5_dti_too_high", (100, 500, 0.65), "UNAFFORDABLE"),
    ("ec6_zero_payment", (0, 500, 0.2), ValueError),
    ("ec6_negative_max", (100, -1, 0.2), ValueError),
    ("ec6_negative_dti", (100, 500, -0.1), ValueError),
])
class TestAssessAffordability(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
