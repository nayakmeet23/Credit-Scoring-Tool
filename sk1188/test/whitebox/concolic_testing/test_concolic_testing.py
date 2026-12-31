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


class TestMonthlyNetIncome(unittest.TestCase):
    """US-20: 6 feasible paths (13 negated PCs are UNSAT)."""

    def test_concolic_exploration(self):
        steps = [
            Step((35000,), 2393.3, "G >= 0 & !taper & T <= 37700 & G > 12570 & G <= 50270",
                 "negate G <= 50270 -> UNSAT; negate G > 12570"),
            Step((9000,), 750.0, "!taper & T <= 37700 & G <= 12570", "negate T <= 37700"),
            Step((75000,), 4504.78, "!taper & T > 37700 & T <= 125140 & G > 50270 "
                 "(G <= 12570 / 50270 UNSAT, T > 125140 UNSAT)", "negate !taper"),
            Step((105000,), 5871.45, "taper & T <= 125140 & G > 50270 (T <= 37700 UNSAT)",
                 "negate T <= 125140"),
            Step((250000,), 12023.87, "taper & T > 125140 & G > 50270", "negate G >= 0"),
            Step((-1,), ValueError, "G < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_monthly_net_income, steps), 6)


class TestEmploymentStability(unittest.TestCase):
    """US-21: 12 feasible paths (3 UNSAT branches)."""

    def test_concolic_exploration(self):
        steps = [
            Step(("PERMANENT", 6), 60, "... & !RET & m<36 & m<12 & m>=3 & !SELF", "negate !SELF"),
            Step(("SELF_EMPLOYED", 6), 25, "... & m>=3 & SELF & m<24 (m>=24 UNSAT)",
                 "negate m >= 3"),
            Step(("SELF_EMPLOYED", 1), 10, "... & m<3 & SELF & m<24 (m>=24 UNSAT)", "negate SELF"),
            Step(("PERMANENT", 1), 45, "... & m<3 & !SELF", "negate m < 12"),
            Step(("PERMANENT", 20), 75, "... & m>=12 & !SELF", "negate !SELF"),
            Step(("SELF_EMPLOYED", 20), 40, "... & m>=12 & SELF & m<24", "negate m < 24"),
            Step(("SELF_EMPLOYED", 30), 50, "... & m>=12 & SELF & m>=24", "negate m < 36"),
            Step(("SELF_EMPLOYED", 40), 65, "... & m>=36 & SELF & m>=24 (m<24 UNSAT)",
                 "negate SELF"),
            Step(("TEMPORARY", 40), 50, "... & m>=36 & !SELF", "negate !RET"),
            Step(("RETIRED", 40), 70, "m>=0 & known & RET", "negate known"),
            Step(("CARER", 40), ValueError, "m>=0 & unknown type", "negate m >= 0"),
            Step(("CARER", -1), ValueError, "m < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, score_employment_stability, steps), 12)


class TestDebtToIncomeRatio(unittest.TestCase):
    """US-22: 6 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((450, 3000), 0.15, "d,i >= 0 & i != 0 & d/i <= 10", "negate d/i <= 10"),
            Step((45000, 3000), 10.0, "... & i != 0 & d/i > 10", "negate i != 0"),
            Step((45000, 0), 10.0, "... & i == 0 & d != 0", "negate d != 0"),
            Step((0, 0), 0.0, "... & i == 0 & d == 0", "negate i >= 0"),
            Step((0, -1), ValueError, "d >= 0 & i < 0", "negate d >= 0"),
            Step((-1, -1), ValueError, "d < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_debt_to_income_ratio, steps), 6)


class TestScoreDebtToIncome(unittest.TestCase):
    """US-23: 6 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((0.38,), 45, "x >= 0 & x >= .20 & x >= .35 & x < .45", "negate x < .45"),
            Step((0.52,), 20, "... & x >= .45 & x < .60", "negate x < .60"),
            Step((0.71,), 0, "... & x >= .60", "negate x >= .35"),
            Step((0.27,), 75, "... & x >= .20 & x < .35", "negate x >= .20"),
            Step((0.11,), 100, "x >= 0 & x < .20", "negate x >= 0"),
            Step((-0.11,), ValueError, "x < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, score_debt_to_income, steps), 6)


class TestDisposableIncome(unittest.TestCase):
    """US-24: the dependants loop gives one path per iteration count; 8 explored here."""

    def test_concolic_exploration(self):
        steps = [
            Step((2600, 800, 150, 1), 600, "all valid & k > 0 & not k > 1 (loop once)", "negate not k > 1"),
            Step((2600, 800, 150, 3), 100, "all valid & k > 2 & not k > 3 (else branch in loop)",
                 "negate k > 0"),
            Step((2600, 800, 150, 0), 900, "all valid & not k > 0 (loop skipped)", "negate k <= 10"),
            Step((2600, 800, 150, 12), ValueError, "amounts ok & k >= 0 & k > 10", "negate k >= 0"),
            Step((2600, 800, 150, -1), ValueError, "amounts ok & k < 0", "negate d >= 0"),
            Step((2600, 800, -150, -1), ValueError, "n,h ok & d < 0", "negate h >= 0"),
            Step((2600, -800, -150, -1), ValueError, "n ok & h < 0", "negate n >= 0"),
            Step((-2600, -800, -150, -1), ValueError, "n < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_disposable_income, steps), 8)


class TestMaxAffordablePayment(unittest.TestCase):
    """US-25: 5 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((700, 10), 630.0, "0 <= b <= 50 & x > 0 & x(1-b/100) >= 25",
                 "negate x(1-b/100) >= 25"),
            Step((20, 10), 0.0, "... & x > 0 & x(1-b/100) < 25", "negate x > 0"),
            Step((-20, 10), 0.0, "0 <= b <= 50 & x <= 0", "negate b <= 50"),
            Step((-20, 60), ValueError, "b >= 0 & b > 50", "negate b >= 0"),
            Step((-20, -60), ValueError, "b < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_max_affordable_payment, steps), 5)


class TestMonthlyRepayment(unittest.TestCase):
    """US-26: 6 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((8000, 9.9, 36), 257.76, "p > 0 & n > 0 & 0 <= r <= 100 & r != 0", "negate r != 0"),
            Step((8000, 0, 36), 222.22, "... & r == 0", "negate r <= 100"),
            Step((8000, 120, 36), ValueError, "p, n ok & r >= 0 & r > 100", "negate r >= 0"),
            Step((8000, -2, 36), ValueError, "p, n ok & r < 0", "negate n > 0"),
            Step((8000, -2, 0), ValueError, "p > 0 & n <= 0", "negate p > 0"),
            Step((0, -2, 0), ValueError, "p <= 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_monthly_repayment, steps), 6)


class TestAssessAffordability(unittest.TestCase):
    """US-27: 8 feasible paths (1 UNSAT branch)."""

    def test_concolic_exploration(self):
        steps = [
            Step((250, 400, 0.2), "AFFORDABLE", "valid & t < .6 & q <= .8a & t < .35",
                 "negate t < .35"),
            Step((250, 400, 0.45), "STRETCHED", "... & q <= .8a & t >= .35 & q <= a (q > a UNSAT)",
                 "negate q <= .8a"),
            Step((380, 400, 0.45), "STRETCHED", "... & q > .8a & q <= a", "negate q <= a"),
            Step((420, 400, 0.45), "UNAFFORDABLE", "... & q > .8a & q > a", "negate t < .6"),
            Step((420, 400, 0.75), "UNAFFORDABLE", "valid & t >= .6", "negate t >= 0"),
            Step((420, 400, -0.75), ValueError, "q > 0 & a >= 0 & t < 0", "negate a >= 0"),
            Step((420, -400, -0.75), ValueError, "q > 0 & a < 0", "negate q > 0"),
            Step((-420, -400, -0.75), ValueError, "q <= 0", "nothing left"),
        ]
        self.assertEqual(explore(self, assess_affordability, steps), 8)


if __name__ == "__main__":
    unittest.main()
