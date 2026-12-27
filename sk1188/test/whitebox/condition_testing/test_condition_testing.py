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


if __name__ == "__main__":
    unittest.main()
