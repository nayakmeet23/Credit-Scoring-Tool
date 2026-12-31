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


class TestMonthlyNetIncome(unittest.TestCase):
    """US-20: oracle = 0 <= net <= gross/12 and net income never falls as salary rises."""

    def test_random_salaries(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            gross = rng.randint(-5000, 250000)
            if gross < 0:
                with self.assertRaises(ValueError):
                    calculate_monthly_net_income(gross)
                continue
            net = calculate_monthly_net_income(gross)
            self.assertGreaterEqual(net, 0)
            self.assertLessEqual(net, gross / 12.0 + 0.01)
            self.assertGreaterEqual(calculate_monthly_net_income(gross + 1000) + 0.01, net)
            if gross <= 12570:
                self.assertAlmostEqual(net, gross / 12.0, places=2)


class TestEmploymentStability(unittest.TestCase):
    """US-21: oracle = independent calculation + range 0-100."""

    def test_random_jobs(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            job = rng.choice(list(EMPLOYMENT_BASE_POINTS) + ["UNKNOWN"])
            months = rng.randint(-3, 80)
            if months < 0 or job == "UNKNOWN":
                with self.assertRaises(ValueError):
                    score_employment_stability(job, months)
                continue
            points = EMPLOYMENT_BASE_POINTS[job]
            if job != "RETIRED":
                points += 30 if months >= 36 else 15 if months >= 12 else -15 if months < 3 else 0
                points -= 10 if job == "SELF_EMPLOYED" and months < 24 else 0
            result = score_employment_stability(job, months)
            self.assertEqual(result, max(0, points))
            self.assertTrue(0 <= result <= 100)


class TestDebtToIncomeRatio(unittest.TestCase):
    """US-22: oracle = ratio x income = debt (when not capped), cap at 10."""

    def test_random_amounts(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            debt, income = rng.randint(-50, 5000), rng.choice([0, rng.randint(-50, 8000)])
            if debt < 0 or income < 0:
                with self.assertRaises(ValueError):
                    calculate_debt_to_income_ratio(debt, income)
                continue
            ratio = calculate_debt_to_income_ratio(debt, income)
            self.assertTrue(0 <= ratio <= 10)
            if income and debt / income <= 10:
                self.assertAlmostEqual(ratio * income, debt, delta=income * 0.0001)


class TestScoreDebtToIncome(unittest.TestCase):
    """US-23: oracle = band table + monotonic (higher DTI never scores higher)."""

    def test_random_ratios(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            dti = round(rng.uniform(-0.3, 1.2), 3)
            if dti < 0:
                with self.assertRaises(ValueError):
                    score_debt_to_income(dti)
                continue
            expected = next((p for limit, p in [(0.20, 100), (0.35, 75), (0.45, 45), (0.60, 20)]
                             if dti < limit), 0)
            self.assertEqual(score_debt_to_income(dti), expected)
            self.assertGreaterEqual(score_debt_to_income(dti), score_debt_to_income(dti + 0.05))


class TestDisposableIncome(unittest.TestCase):
    """US-24: oracle = each extra pound of cost lowers the result by exactly one pound."""

    def test_random_households(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            net, housing, debts = rng.randint(-10, 6000), rng.randint(-10, 2000), rng.randint(-10, 1500)
            dependants = rng.randint(-1, 11)
            if min(net, housing, debts) < 0 or not 0 <= dependants <= 10:
                with self.assertRaises(ValueError):
                    calculate_disposable_income(net, housing, debts, dependants)
                continue
            result = calculate_disposable_income(net, housing, debts, dependants)
            self.assertAlmostEqual(
                calculate_disposable_income(net, housing + 1, debts, dependants), result - 1)
            self.assertLessEqual(result, net - housing - debts - 750)


class TestMaxAffordablePayment(unittest.TestCase):
    """US-25: oracle = result is 0 or between 25 and the disposable income."""

    def test_random_inputs(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            disposable, buffer = round(rng.uniform(-500, 3000), 2), rng.randint(-10, 60)
            if not 0 <= buffer <= 50:
                with self.assertRaises(ValueError):
                    calculate_max_affordable_payment(disposable, buffer)
                continue
            result = calculate_max_affordable_payment(disposable, buffer)
            self.assertTrue(result == 0 or 25 <= result <= disposable)


class TestMonthlyRepayment(unittest.TestCase):
    """US-26: oracle = total repaid >= principal; a loan schedule pays off to ~0."""

    def test_random_loans(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            principal, rate, term = rng.randint(-100, 50000), round(rng.uniform(-5, 110), 1), \
                rng.randint(-2, 84)
            if principal <= 0 or term <= 0 or not 0 <= rate <= 100:
                with self.assertRaises(ValueError):
                    calculate_monthly_repayment(principal, rate, term)
                continue
            payment = calculate_monthly_repayment(principal, rate, term)
            self.assertGreaterEqual(payment * term, principal - 0.01 * term)
            balance = float(principal)
            for _ in range(term):
                balance = balance * (1 + rate / 1200.0) - payment
            self.assertLess(abs(balance), 0.01 * term * (1 + rate / 100.0) ** (term / 12.0) + 1)


class TestAssessAffordability(unittest.TestCase):
    """US-27: oracle = independent rules."""

    def test_random_cases(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            payment, maximum = rng.randint(-10, 1200), rng.randint(-10, 1000)
            dti = round(rng.uniform(-0.1, 0.9), 3)
            if payment <= 0 or maximum < 0 or dti < 0:
                with self.assertRaises(ValueError):
                    assess_affordability(payment, maximum, dti)
                continue
            if dti >= 0.60 or payment > maximum:
                expected = "UNAFFORDABLE"
            elif payment <= 0.8 * maximum and dti < 0.35:
                expected = "AFFORDABLE"
            else:
                expected = "STRETCHED"
            self.assertEqual(assess_affordability(payment, maximum, dti), expected)


if __name__ == "__main__":
    unittest.main()
