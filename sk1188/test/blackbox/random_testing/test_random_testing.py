"""Black-box testing - Random-Based Testing.
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Technique: inputs drawn at random from the whole domain; each test uses an
ORACLE (independent re-statement of the specification or invariants such
as "a higher salary never gives lower take-home pay"). Fixed seed for
repeatable runs. Tool: Python unittest + the standard random module.
The tests Pynguin generated with its RANDOM algorithm (Lab 9) are in
test_pynguin_random.py in this package.
"""

import random
import unittest

from credit_scoring.affordability import AffordabilityCalculator, EMPLOYMENT_BASE_POINTS, EMPLOYMENT_STATUSES
assess_affordability = AffordabilityCalculator.assess_affordability
calculate_debt_to_income_ratio = AffordabilityCalculator.calculate_debt_to_income_ratio
calculate_disposable_income = AffordabilityCalculator.calculate_disposable_income
calculate_max_affordable_payment = AffordabilityCalculator.calculate_max_affordable_payment
calculate_monthly_net_income = AffordabilityCalculator.calculate_monthly_net_income
calculate_monthly_repayment = AffordabilityCalculator.calculate_monthly_repayment
score_debt_to_income = AffordabilityCalculator.score_debt_to_income
score_employment_stability = AffordabilityCalculator.score_employment_stability
validate_annual_income = AffordabilityCalculator.validate_annual_income

SEED = 7095
RUNS = 500


class TestValidateAnnualIncome(unittest.TestCase):
    """US-19: oracle = independent decision rules."""

    def test_random_incomes(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            status = rng.choice(list(EMPLOYMENT_STATUSES) + ["OTHER"])
            income = rng.choice([rng.randint(-1000, 1500), rng.randint(0, 300000),
                                 rng.randint(9000000, 11000000)])
            if status == "OTHER":
                with self.assertRaises(ValueError):
                    validate_annual_income(income, status)
                continue
            if income < 0 or income > 10000000:
                expected = "INVALID"
            elif ((status == "UNEMPLOYED" and income > 20000)
                  or (status in ("EMPLOYED", "SELF_EMPLOYED") and income < 1000)
                  or (status == "SELF_EMPLOYED" and income > 150000)):
                expected = "VERIFY"
            else:
                expected = "VALID"
            self.assertEqual(validate_annual_income(income, status), expected, (income, status))


if __name__ == "__main__":
    unittest.main()
