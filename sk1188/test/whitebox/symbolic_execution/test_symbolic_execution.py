"""Research component - Symbolic Execution.
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Inputs are replaced by symbols (see SYMBOL_LEGEND). Each branch forks the
symbolic execution and adds its predicate to the path condition (PC);
intermediate values are substituted (e.g. taxable income T(G) in US-20).
Every leaf is a SymbolicPath; contradictory PCs are pruned as INFEASIBLE
leaves (X1, X2, ...). The tax function shows how much pruning matters:
of 19 leaves only 6 are feasible. Concrete inputs were chosen to satisfy
each PC (we act as the constraint solver) and the tests check both the PC
and the result. Trees: docs/symbolic_trees/sk1188/.
Tool: unittest + test_support.symbolic.
"""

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
from test_support.symbolic import SymbolicPath as P
from test_support.symbolic import symbolic_cases

SYMBOL_LEGEND = {
    "validate_annual_income": "i = annual_income, s = employment_status",
    "calculate_monthly_net_income": "G = annual_gross, T(G) = taxable income after allowance",
    "score_employment_stability": "e = employment_type, m = months_in_role",
    "calculate_debt_to_income_ratio": "d = monthly_debt_payments, i = gross_monthly_income",
    "score_debt_to_income": "x = dti",
    "calculate_disposable_income": ("n = net_monthly_income, h = housing_cost, "
                                    "d = monthly_debt_payments, k = dependants"),
    "calculate_max_affordable_payment": "x = disposable_income, b = buffer_percent",
    "calculate_monthly_repayment": "p = principal, r = annual_rate_percent, n = term_months",
    "assess_affordability": "q = requested_payment, a = max_affordable_payment, t = dti",
}


def X(path_id, conditions, note):
    """An infeasible leaf of the tree."""
    return P(path_id, conditions, None, None, feasible=False, note=note)


# US-19 validate_annual_income(i, s)
INCOME_HELPERS = {"STATUSES": EMPLOYMENT_STATUSES}
UNKNOWN, NEG, BIG = "s not in STATUSES", "i < 0", "i > 10000000"
UNEMP, HIGH = "s == 'UNEMPLOYED'", "i > 20000"
WORKS, LOW = "s in ('EMPLOYED', 'SELF_EMPLOYED')", "i < 1000"
SELF, HUGE = "s == 'SELF_EMPLOYED'", "i > 150000"
START = [(UNKNOWN, False), (NEG, False), (BIG, False)]
INCOME_PATHS = [
    P("P1", [(UNKNOWN, True)], {"i": 1000, "s": "PIRATE"}, ValueError),
    P("P2", [(UNKNOWN, False), (NEG, True)], {"i": -1, "s": "EMPLOYED"}, "INVALID"),
    P("P3", [(UNKNOWN, False), (NEG, False), (BIG, True)], {"i": 10000001, "s": "EMPLOYED"},
      "INVALID"),
    P("P4", START + [(UNEMP, True), (HIGH, True)], {"i": 25000, "s": "UNEMPLOYED"}, "VERIFY"),
    P("P5", START + [(UNEMP, True), (HIGH, False), (WORKS, False), (SELF, False)],
      {"i": 9000, "s": "UNEMPLOYED"}, "VALID"),
    X("X1", START + [(UNEMP, True), (HIGH, False), (WORKS, True)],
      "s == 'UNEMPLOYED' is not EMPLOYED or SELF_EMPLOYED"),
    X("X2", START + [(UNEMP, True), (HIGH, False), (WORKS, False), (SELF, True)],
      "s == 'UNEMPLOYED' contradicts s == 'SELF_EMPLOYED'"),
    P("P6", START + [(UNEMP, False), (WORKS, True), (LOW, True)], {"i": 500, "s": "EMPLOYED"},
      "VERIFY"),
    P("P7", START + [(UNEMP, False), (WORKS, True), (LOW, False), (SELF, True), (HUGE, True)],
      {"i": 200000, "s": "SELF_EMPLOYED"}, "VERIFY"),
    P("P8", START + [(UNEMP, False), (WORKS, True), (LOW, False), (SELF, True), (HUGE, False)],
      {"i": 60000, "s": "SELF_EMPLOYED"}, "VALID"),
    P("P9", START + [(UNEMP, False), (WORKS, True), (LOW, False), (SELF, False)],
      {"i": 60000, "s": "EMPLOYED"}, "VALID"),
    P("P10", START + [(UNEMP, False), (WORKS, False), (SELF, False)],
      {"i": 500, "s": "STUDENT"}, "VALID"),
    X("X3", START + [(UNEMP, False), (WORKS, False), (SELF, True)],
      "SELF_EMPLOYED is inside the EMPLOYED/SELF_EMPLOYED set"),
]


@symbolic_cases(validate_annual_income, INCOME_PATHS, ["i", "s"], INCOME_HELPERS)
class TestValidateAnnualIncome(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
