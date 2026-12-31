"""White-box testing - Mutation Testing (tests that kill live mutants).
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Technique (Lecture 10 / Lab 10). tools/mutation_analysis.py made 398 mutants
of this module (AOR, ROR, COR, UOI and constant replacement) and ran our
other test packages against them. 18 mutants stayed live. Each one was
checked by hand:
  * 11 are equivalent mutants (for example "<=" -> "<" on a tax band edge,
    where both formulas give the same amount) and are listed with the
    reason in tools/equivalent_mutants/sk1188.json;
  * 7 changed the number of decimal places of a money result. Our other
    tests compare money with assertAlmostEqual(places=2), which cannot see
    a third decimal, so the tests below compare exact values.
test_mutation_score.py re-runs the analysis and fails if a mutant that is
not known to be equivalent survives. The Pynguin-generated mutation tests
are in test_pynguin_mutation.py.
Tool: unittest + tools/mutation_analysis.py (+ Pynguin MUTATION_ANALYSIS).
"""

import unittest

from credit_scoring.affordability import AffordabilityCalculator
calculate_debt_to_income_ratio = AffordabilityCalculator.calculate_debt_to_income_ratio
calculate_disposable_income = AffordabilityCalculator.calculate_disposable_income
calculate_max_affordable_payment = AffordabilityCalculator.calculate_max_affordable_payment
calculate_monthly_net_income = AffordabilityCalculator.calculate_monthly_net_income
calculate_monthly_repayment = AffordabilityCalculator.calculate_monthly_repayment


class TestKillRoundingMutants(unittest.TestCase):
    """Each money result is rounded to whole pence (2 decimals)."""

    def test_net_income_round_2_to_3(self):
        """Mutant `round(..., 3)` in US-20: 10,000 a year (no tax, no NI) is 833.33 a month."""
        self.assertEqual(calculate_monthly_net_income(10000), 833.33)

    def test_dti_round_4_to_5(self):
        """Mutant `round(ratio, 5)` in US-22: 1 / 3 is reported as 0.3333."""
        self.assertEqual(calculate_debt_to_income_ratio(1, 3), 0.3333)

    def test_disposable_round_2_to_3(self):
        """Mutant `round(..., 3)` in US-24: 1000.126 - 750 living costs = 250.13."""
        self.assertEqual(calculate_disposable_income(1000.126, 0, 0, 0), 250.13)

    def test_disposable_round_2_to_1(self):
        """Mutant `round(..., 1)` in US-24: 1000.25 - 750 = 250.25 keeps both decimals."""
        self.assertEqual(calculate_disposable_income(1000.25, 0, 0, 0), 250.25)

    def test_max_payment_round_2_to_3(self):
        """Mutant `round(affordable, 3)` in US-25: 100.555 with no buffer -> 100.56."""
        self.assertEqual(calculate_max_affordable_payment(100.555, 0), 100.56)

    def test_repayment_round_2_to_3(self):
        """Mutant `round(payment, 3)` in US-26: 1,000 at 5% over 7 months -> 145.25."""
        self.assertEqual(calculate_monthly_repayment(1000, 5, 7), 145.25)

    def test_zero_rate_repayment_round_2_to_3(self):
        """Mutant `round(principal / term_months, 3)` in US-26: 1,000 / 7 -> 142.86."""
        self.assertEqual(calculate_monthly_repayment(1000, 0, 7), 142.86)


if __name__ == "__main__":
    unittest.main()
