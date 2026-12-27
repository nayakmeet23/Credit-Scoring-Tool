"""Research component - Concolic Testing (concrete + symbolic).
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Each test is one concolic exploration: run a concrete input, record its
path (bytecode trace) and path condition, negate the last un-negated
predicate (depth-first), solve for the next input, repeat. Branches whose
negated PC has no solution are marked "UNSAT" (these match the infeasible
leaves of the symbolic trees). explore() fails if any step does not reach
a new path. Tool: unittest + test_support.concolic + coverage.py.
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
from test_support.concolic import ConcolicStep as Step
from test_support.concolic import explore


class TestValidateAnnualIncome(unittest.TestCase):
    """US-19: 10 feasible paths (3 UNSAT branches)."""

    def test_concolic_exploration(self):
        steps = [
            Step((42000, "EMPLOYED"), "VALID", "known & in range & !UNEMP & WORKS & !LOW & !SELF",
                 "negate !SELF"),
            Step((42000, "SELF_EMPLOYED"), "VALID", "... & SELF & !HUGE", "negate !HUGE"),
            Step((160000, "SELF_EMPLOYED"), "VERIFY", "... & SELF & HUGE", "negate !LOW"),
            Step((600, "SELF_EMPLOYED"), "VERIFY", "... & WORKS & LOW", "negate WORKS"),
            Step((600, "RETIRED"), "VALID", "... & !UNEMP & !WORKS & !SELF (SELF UNSAT)",
                 "negate !UNEMP"),
            Step((600, "UNEMPLOYED"), "VALID", "... & UNEMP & !HIGH (WORKS, SELF UNSAT)",
                 "negate !HIGH"),
            Step((60000, "UNEMPLOYED"), "VERIFY", "... & UNEMP & HIGH", "negate i <= 10m"),
            Step((20000000, "UNEMPLOYED"), "INVALID", "known & i >= 0 & i > 10m", "negate i >= 0"),
            Step((-5, "UNEMPLOYED"), "INVALID", "known & i < 0", "negate known status"),
            Step((-5, "ASTRONAUT"), ValueError, "unknown status", "nothing left"),
        ]
        self.assertEqual(explore(self, validate_annual_income, steps), 10)


if __name__ == "__main__":
    unittest.main()
