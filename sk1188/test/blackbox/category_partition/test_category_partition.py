"""Black-box testing - Category Partition (TSLgenerator).
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Technique (Lab 8, Ostrand & Balcer): for each function the parameters and
environment are split into categories, each category into choices, and
constraints are added ([error] and [single] give one frame, [property X] /
[if X] remove combinations that cannot happen). The specification for each
user story is in tsl/<story>_<function>.txt and the frames TSLgenerator
produced from it are in tsl/<story>_<function>.tsl:

    TSLgenerator-linux tsl/US-xx_<function>.txt -o tsl/US-xx_<function>.tsl

Every frame becomes exactly one test case below (frame number, concrete
inputs chosen for its choices, expected result). The last test of each class
checks that no frame was skipped.
Tool: TSLgenerator + Python unittest (run with coverage.py).
"""

import os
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
from test_support.tsl import tsl_frames

TSL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tsl")


# US-19 validate_annual_income - 17 frames from tsl/US-19_validate_annual_income.tsl
@tsl_frames(validate_annual_income, os.path.join(TSL, "US-19_validate_annual_income.tsl"), [
    (1, (60000, 'INTERN'), ValueError),
    (2, (60000, 'RETIRED'), 'VALID'),
    (3, (60000, 'STUDENT'), 'VALID'),
    (4, (-1, 'EMPLOYED'), 'INVALID'),
    (5, (10000001, 'EMPLOYED'), 'INVALID'),
    (6, (500, 'EMPLOYED'), 'VERIFY'),
    (7, (15000, 'EMPLOYED'), 'VALID'),
    (8, (60000, 'EMPLOYED'), 'VALID'),
    (9, (200000, 'EMPLOYED'), 'VALID'),
    (10, (500, 'SELF_EMPLOYED'), 'VERIFY'),
    (11, (15000, 'SELF_EMPLOYED'), 'VALID'),
    (12, (60000, 'SELF_EMPLOYED'), 'VALID'),
    (13, (200000, 'SELF_EMPLOYED'), 'VERIFY'),
    (14, (500, 'UNEMPLOYED'), 'VALID'),
    (15, (15000, 'UNEMPLOYED'), 'VALID'),
    (16, (60000, 'UNEMPLOYED'), 'VERIFY'),
    (17, (200000, 'UNEMPLOYED'), 'VERIFY'),
])
class TestValidateAnnualIncomeFrames(unittest.TestCase):
    pass


# US-20 calculate_monthly_net_income - 11 frames from tsl/US-20_calculate_monthly_net_income.tsl
@tsl_frames(calculate_monthly_net_income, os.path.join(TSL, "US-20_calculate_monthly_net_income.tsl"), [
    (1, (-1,), ValueError),
    (2, (0,), 0.0),
    (3, (10000,), 833.33),
    (4, (12571,), 1047.56),
    (5, (30000,), 2093.3),
    (6, (50271,), 3309.55),
    (7, (80000,), 4746.45),
    (8, (100001,), 5713.15),
    (9, (110000,), 6029.78),
    (10, (125141,), 6509.26),
    (11, (150000,), 7607.2),
])
class TestCalculateMonthlyNetIncomeFrames(unittest.TestCase):
    pass


# US-21 score_employment_stability - 15 frames from tsl/US-21_score_employment_stability.tsl
@tsl_frames(score_employment_stability, os.path.join(TSL, "US-21_score_employment_stability.tsl"), [
    (1, ('FREELANCE', 18), ValueError),
    (2, ('CONTRACT', 18), 55),
    (3, ('TEMPORARY', 18), 35),
    (4, ('RETIRED', 18), 70),
    (5, ('PERMANENT', -1), ValueError),
    (6, ('PERMANENT', 1), 45),
    (7, ('PERMANENT', 6), 60),
    (8, ('PERMANENT', 18), 75),
    (9, ('PERMANENT', 30), 75),
    (10, ('PERMANENT', 40), 90),
    (11, ('SELF_EMPLOYED', 1), 10),
    (12, ('SELF_EMPLOYED', 6), 25),
    (13, ('SELF_EMPLOYED', 18), 40),
    (14, ('SELF_EMPLOYED', 30), 50),
    (15, ('SELF_EMPLOYED', 40), 65),
])
class TestScoreEmploymentStabilityFrames(unittest.TestCase):
    pass


# US-22 calculate_debt_to_income_ratio - 7 frames from tsl/US-22_calculate_debt_to_income_ratio.tsl
@tsl_frames(calculate_debt_to_income_ratio, os.path.join(TSL, "US-22_calculate_debt_to_income_ratio.tsl"), [
    (1, (-1, 3000), ValueError),
    (2, (600, -1), ValueError),
    (3, (0, 0), 0.0),
    (4, (0, 3000), 0.0),
    (5, (600, 0), 10.0),
    (6, (600, 3000), 0.2),
    (7, (50000, 3000), 10.0),
])
class TestCalculateDebtToIncomeRatioFrames(unittest.TestCase):
    pass


# US-23 score_debt_to_income - 11 frames from tsl/US-23_score_debt_to_income.tsl
@tsl_frames(score_debt_to_income, os.path.join(TSL, "US-23_score_debt_to_income.tsl"), [
    (1, (-0.01,), ValueError),
    (2, (0.0,), 100),
    (3, (0.19,), 100),
    (4, (0.2,), 75),
    (5, (0.34,), 75),
    (6, (0.35,), 45),
    (7, (0.44,), 45),
    (8, (0.45,), 20),
    (9, (0.59,), 20),
    (10, (0.6,), 0),
    (11, (3.0,), 0),
])
class TestScoreDebtToIncomeFrames(unittest.TestCase):
    pass


# US-24 calculate_disposable_income - 12 frames from tsl/US-24_calculate_disposable_income.tsl
@tsl_frames(calculate_disposable_income, os.path.join(TSL, "US-24_calculate_disposable_income.tsl"), [
    (1, (-1, 900, 0, 0), ValueError),
    (2, (0, 900, 0, 0), -1650),
    (3, (3200, -1, 0, 0), ValueError),
    (4, (3200, 0, 0, 0), 2450),
    (5, (3200, 900, -1, 0), ValueError),
    (6, (3200, 900, 0, 11), ValueError),
    (7, (3200, 900, 0, 0), 1550),
    (8, (3200, 900, 0, 2), 950),
    (9, (3200, 900, 0, 5), 350),
    (10, (3200, 900, 250, 0), 1300),
    (11, (3200, 900, 250, 2), 700),
    (12, (3200, 900, 250, 5), 100),
])
class TestCalculateDisposableIncomeFrames(unittest.TestCase):
    pass


# US-25 calculate_max_affordable_payment - 8 frames from tsl/US-25_calculate_max_affordable_payment.tsl
@tsl_frames(calculate_max_affordable_payment, os.path.join(TSL, "US-25_calculate_max_affordable_payment.tsl"), [
    (1, (1000, -1), ValueError),
    (2, (1000, 51), ValueError),
    (3, (-100, 0), 0.0),
    (4, (-100, 20), 0.0),
    (5, (30, 0), 30.0),
    (6, (30, 20), 0.0),
    (7, (1000, 0), 1000.0),
    (8, (1000, 20), 800.0),
])
class TestCalculateMaxAffordablePaymentFrames(unittest.TestCase):
    pass


# US-26 calculate_monthly_repayment - 9 frames from tsl/US-26_calculate_monthly_repayment.tsl
@tsl_frames(calculate_monthly_repayment, os.path.join(TSL, "US-26_calculate_monthly_repayment.tsl"), [
    (1, (0, 5.9, 12), ValueError),
    (2, (6000, 101, 12), ValueError),
    (3, (6000, 5.9, 0), ValueError),
    (4, (6000, 0, 12), 500.0),
    (5, (6000, 0, 84), 71.43),
    (6, (6000, 5.9, 12), 516.12),
    (7, (6000, 5.9, 84), 87.36),
    (8, (6000, 29.9, 12), 584.63),
    (9, (6000, 29.9, 84), 171.15),
])
class TestCalculateMonthlyRepaymentFrames(unittest.TestCase):
    pass


# US-27 assess_affordability - 12 frames from tsl/US-27_assess_affordability.tsl
@tsl_frames(assess_affordability, os.path.join(TSL, "US-27_assess_affordability.tsl"), [
    (1, (0, 1000, 0.2), ValueError),
    (2, (500, -1, 0.2), ValueError),
    (3, (500, 1000, -0.1), ValueError),
    (4, (500, 1000, 0.2), 'AFFORDABLE'),
    (5, (500, 1000, 0.4), 'STRETCHED'),
    (6, (500, 1000, 0.7), 'UNAFFORDABLE'),
    (7, (900, 1000, 0.2), 'STRETCHED'),
    (8, (900, 1000, 0.4), 'STRETCHED'),
    (9, (900, 1000, 0.7), 'UNAFFORDABLE'),
    (10, (1200, 1000, 0.2), 'UNAFFORDABLE'),
    (11, (1200, 1000, 0.4), 'UNAFFORDABLE'),
    (12, (1200, 1000, 0.7), 'UNAFFORDABLE'),
])
class TestAssessAffordabilityFrames(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
