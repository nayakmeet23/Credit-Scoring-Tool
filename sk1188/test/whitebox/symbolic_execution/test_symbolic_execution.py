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


# US-20 calculate_monthly_net_income(G)
def _taxable(gross):
    allowance = 12570
    if gross > 100000:
        allowance = max(0, 12570 - (gross - 100000) / 2)
    return max(0, gross - allowance)


TAX_HELPERS = {"T": _taxable}
G_NEG, TAPER = "G < 0", "G > 100000"
B1, B2 = "T(G) <= 37700", "T(G) <= 125140"
N1, N2 = "G <= 12570", "G <= 50270"
NO_TAPER = [(G_NEG, False), (TAPER, False)]
TAPERED = [(G_NEG, False), (TAPER, True)]
TAX_PATHS = [
    P("P1", [(G_NEG, True)], {"G": -1}, ValueError),
    P("P2", NO_TAPER + [(B1, True), (N1, True)], {"G": 10000}, 833.33,
      symbolic_output="(G - 0.2T) / 12"),
    P("P3", NO_TAPER + [(B1, True), (N1, False), (N2, True)], {"G": 25000}, 1793.3,
      symbolic_output="(G - 0.2T - 0.08(G-12570)) / 12"),
    X("X1", NO_TAPER + [(B1, True), (N1, False), (N2, False)],
      "T(G) <= 37,700 without taper means G <= 50,270"),
    X("X2", NO_TAPER + [(B1, False), (B2, True), (N1, True)],
      "T(G) > 37,700 means G > 50,270"),
    X("X3", NO_TAPER + [(B1, False), (B2, True), (N1, False), (N2, True)],
      "T(G) > 37,700 means G > 50,270"),
    P("P4", NO_TAPER + [(B1, False), (B2, True), (N1, False), (N2, False)], {"G": 70000}, 4263.12,
      symbolic_output="(G - 7540 - 0.4(T-37700) - 3016 - 0.02(G-50270)) / 12"),
    X("X4", NO_TAPER + [(B1, False), (B2, False)], "G <= 100,000 gives T(G) <= 87,430"),
    X("X5", TAPERED + [(B1, True)], "G > 100,000 gives T(G) > 87,430"),
    X("X6", TAPERED + [(B1, False), (B2, True), (N1, True)], "G > 100,000 contradicts G <= 12,570"),
    X("X7", TAPERED + [(B1, False), (B2, True), (N1, False), (N2, True)],
      "G > 100,000 contradicts G <= 50,270"),
    P("P5", TAPERED + [(B1, False), (B2, True), (N1, False), (N2, False)], {"G": 115000}, 6188.12,
      symbolic_output="(G - 7540 - 0.4(T-37700) - NI_upper) / 12"),
    X("X8", TAPERED + [(B1, False), (B2, False), (N1, True)], "G > 100,000 contradicts G <= 12,570"),
    X("X9", TAPERED + [(B1, False), (B2, False), (N1, False), (N2, True)],
      "G > 100,000 contradicts G <= 50,270"),
    P("P6", TAPERED + [(B1, False), (B2, False), (N1, False), (N2, False)], {"G": 180000}, 8932.2,
      symbolic_output="(G - 42516 - 0.45(T-125140) - NI_upper) / 12"),
]


@symbolic_cases(calculate_monthly_net_income, TAX_PATHS, ["G"], TAX_HELPERS)
class TestMonthlyNetIncome(unittest.TestCase):
    pass


# US-21 score_employment_stability(e, m)
JOB_HELPERS = {"BASE": EMPLOYMENT_BASE_POINTS}
M_NEG, J_UNKNOWN, RETIRED = "m < 0", "e not in BASE", "e == 'RETIRED'"
GE36, GE12, LT3 = "m >= 36", "m >= 12", "m < 3"
IS_SELF, UNDER24 = "e == 'SELF_EMPLOYED'", "m < 24"
S = [(M_NEG, False), (J_UNKNOWN, False), (RETIRED, False)]
A36 = S + [(GE36, True)]
A12 = S + [(GE36, False), (GE12, True)]
A3 = S + [(GE36, False), (GE12, False), (LT3, True)]
MID = S + [(GE36, False), (GE12, False), (LT3, False)]
JOB_PATHS = [
    P("P1", [(M_NEG, True)], {"e": "PERMANENT", "m": -1}, ValueError),
    P("P2", [(M_NEG, False), (J_UNKNOWN, True)], {"e": "INTERN", "m": 3}, ValueError),
    P("P3", [(M_NEG, False), (J_UNKNOWN, False), (RETIRED, True)], {"e": "RETIRED", "m": 3}, 70,
      symbolic_output="BASE[e]"),
    P("P4", A36 + [(IS_SELF, False)], {"e": "CONTRACT", "m": 50}, 70, symbolic_output="BASE[e]+30"),
    P("P5", A36 + [(IS_SELF, True), (UNDER24, False)], {"e": "SELF_EMPLOYED", "m": 36}, 65,
      symbolic_output="BASE[e]+30"),
    X("X1", A36 + [(IS_SELF, True), (UNDER24, True)], "m >= 36 contradicts m < 24"),
    P("P6", A12 + [(IS_SELF, False)], {"e": "CONTRACT", "m": 20}, 55, symbolic_output="BASE[e]+15"),
    P("P7", A12 + [(IS_SELF, True), (UNDER24, True)], {"e": "SELF_EMPLOYED", "m": 12}, 40,
      symbolic_output="BASE[e]+15-10"),
    P("P8", A12 + [(IS_SELF, True), (UNDER24, False)], {"e": "SELF_EMPLOYED", "m": 35}, 50,
      symbolic_output="BASE[e]+15"),
    P("P9", A3 + [(IS_SELF, False)], {"e": "CONTRACT", "m": 2}, 25, symbolic_output="BASE[e]-15"),
    P("P10", A3 + [(IS_SELF, True), (UNDER24, True)], {"e": "SELF_EMPLOYED", "m": 0}, 10,
      symbolic_output="BASE[e]-15-10"),
    X("X2", A3 + [(IS_SELF, True), (UNDER24, False)], "m < 3 contradicts m >= 24"),
    P("P11", MID + [(IS_SELF, False)], {"e": "CONTRACT", "m": 3}, 40, symbolic_output="BASE[e]"),
    P("P12", MID + [(IS_SELF, True), (UNDER24, True)], {"e": "SELF_EMPLOYED", "m": 11}, 25,
      symbolic_output="BASE[e]-10"),
    X("X3", MID + [(IS_SELF, True), (UNDER24, False)], "m < 12 contradicts m >= 24"),
]


@symbolic_cases(score_employment_stability, JOB_PATHS, ["e", "m"], JOB_HELPERS)
class TestEmploymentStability(unittest.TestCase):
    pass


# US-22 calculate_debt_to_income_ratio(d, i)
DTI_PATHS = [
    P("P1", [("d < 0", True)], {"d": -1, "i": 10}, ValueError),
    P("P2", [("d < 0", False), ("i < 0", True)], {"d": 1, "i": -10}, ValueError),
    P("P3", [("d < 0", False), ("i < 0", False), ("i == 0", True), ("d == 0", True)],
      {"d": 0, "i": 0}, 0.0),
    P("P4", [("d < 0", False), ("i < 0", False), ("i == 0", True), ("d == 0", False)],
      {"d": 5, "i": 0}, 10.0),
    P("P5", [("d < 0", False), ("i < 0", False), ("i == 0", False), ("d / i > 10", True)],
      {"d": 500, "i": 10}, 10.0),
    P("P6", [("d < 0", False), ("i < 0", False), ("i == 0", False), ("d / i > 10", False)],
      {"d": 300, "i": 1000}, 0.3, symbolic_output="round(d / i, 4)"),
]


@symbolic_cases(calculate_debt_to_income_ratio, DTI_PATHS, ["d", "i"])
class TestDebtToIncomeRatio(unittest.TestCase):
    pass


# US-23 score_debt_to_income(x)
DTI_BANDS = ["x < 0.20", "x < 0.35", "x < 0.45", "x < 0.60"]
SCORE_DTI_PATHS = [P("P1", [("x < 0", True)], {"x": -0.1}, ValueError)]
for _i, (_points, _value) in enumerate([(100, 0.1), (75, 0.3), (45, 0.4), (20, 0.5)]):
    SCORE_DTI_PATHS.append(P(
        "P{}".format(_i + 2),
        [("x < 0", False)] + [(b, False) for b in DTI_BANDS[:_i]] + [(DTI_BANDS[_i], True)],
        {"x": _value}, _points))
SCORE_DTI_PATHS.append(P("P6", [("x < 0", False)] + [(b, False) for b in DTI_BANDS],
                         {"x": 0.8}, 0))


@symbolic_cases(score_debt_to_income, SCORE_DTI_PATHS, ["x"])
class TestScoreDebtToIncome(unittest.TestCase):
    pass


# US-24 calculate_disposable_income(n, h, d, k)
# The dependants loop is unrolled: iteration i is taken while k > i. Inside the
# loop the test `child < 2` uses the concrete counter, so it adds no new
# symbolic branch. k is bounded by 10, so there are 11 loop paths (P6-P16).
D_OK = [("n < 0", False), ("h < 0", False), ("d < 0", False), ("k < 0", False), ("k > 10", False)]
DISPOSABLE_PATHS = [
    P("P1", [("n < 0", True)], {"n": -1, "h": 0, "d": 0, "k": 0}, ValueError),
    P("P2", [("n < 0", False), ("h < 0", True)], {"n": 0, "h": -1, "d": 0, "k": 0}, ValueError),
    P("P3", [("n < 0", False), ("h < 0", False), ("d < 0", True)], {"n": 0, "h": 0, "d": -1, "k": 0},
      ValueError),
    P("P4", D_OK[:3] + [("k < 0", True)], {"n": 0, "h": 0, "d": 0, "k": -1}, ValueError),
    P("P5", D_OK[:4] + [("k > 10", True)], {"n": 0, "h": 0, "d": 0, "k": 11}, ValueError),
    P("P6", D_OK + [("k > 0", False)], {"n": 4000, "h": 1000, "d": 200, "k": 0}, 2050,
      symbolic_output="n - h - d - (750 + 300k)  [loop runs 0 times]"),
    P("P7", D_OK + [("k > 0", True), ("k > 1", False)], {"n": 4000, "h": 1000, "d": 200, "k": 1}, 1750,
      symbolic_output="n - h - d - (750 + 300k)  [loop runs 1 time]"),
    P("P8", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", False)], {"n": 4000, "h": 1000, "d": 200, "k": 2}, 1450,
      symbolic_output="n - h - d - (750 + 300k)  [loop runs 2 times]"),
    P("P9", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", True), ("k > 3", False)], {"n": 4000, "h": 1000, "d": 200, "k": 3}, 1250,
      symbolic_output="n - h - d - (1350 + 200(k-2))  [loop runs 3 times]"),
    P("P10", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", True), ("k > 3", True), ("k > 4", False)], {"n": 4000, "h": 1000, "d": 200, "k": 4}, 1050,
      symbolic_output="n - h - d - (1350 + 200(k-2))  [loop runs 4 times]"),
    P("P11", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", True), ("k > 3", True), ("k > 4", True), ("k > 5", False)], {"n": 4000, "h": 1000, "d": 200, "k": 5}, 850,
      symbolic_output="n - h - d - (1350 + 200(k-2))  [loop runs 5 times]"),
    P("P12", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", True), ("k > 3", True), ("k > 4", True), ("k > 5", True), ("k > 6", False)], {"n": 4000, "h": 1000, "d": 200, "k": 6}, 650,
      symbolic_output="n - h - d - (1350 + 200(k-2))  [loop runs 6 times]"),
    P("P13", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", True), ("k > 3", True), ("k > 4", True), ("k > 5", True), ("k > 6", True), ("k > 7", False)], {"n": 4000, "h": 1000, "d": 200, "k": 7}, 450,
      symbolic_output="n - h - d - (1350 + 200(k-2))  [loop runs 7 times]"),
    P("P14", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", True), ("k > 3", True), ("k > 4", True), ("k > 5", True), ("k > 6", True), ("k > 7", True), ("k > 8", False)], {"n": 4000, "h": 1000, "d": 200, "k": 8}, 250,
      symbolic_output="n - h - d - (1350 + 200(k-2))  [loop runs 8 times]"),
    P("P15", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", True), ("k > 3", True), ("k > 4", True), ("k > 5", True), ("k > 6", True), ("k > 7", True), ("k > 8", True), ("k > 9", False)], {"n": 4000, "h": 1000, "d": 200, "k": 9}, 50,
      symbolic_output="n - h - d - (1350 + 200(k-2))  [loop runs 9 times]"),
    P("P16", D_OK + [("k > 0", True), ("k > 1", True), ("k > 2", True), ("k > 3", True), ("k > 4", True), ("k > 5", True), ("k > 6", True), ("k > 7", True), ("k > 8", True), ("k > 9", True), ("k > 10", False)], {"n": 4000, "h": 1000, "d": 200, "k": 10}, -150,
      symbolic_output="n - h - d - (1350 + 200(k-2))  [loop runs 10 times]"),
]


@symbolic_cases(calculate_disposable_income, DISPOSABLE_PATHS, ["n", "h", "d", "k"])
class TestDisposableIncome(unittest.TestCase):
    pass


# US-25 calculate_max_affordable_payment(x, b)
SMALL = "x * (1 - b / 100.0) < 25"
MAX_PAY_PATHS = [
    P("P1", [("b < 0", True)], {"x": 100, "b": -1}, ValueError),
    P("P2", [("b < 0", False), ("b > 50", True)], {"x": 100, "b": 51}, ValueError),
    P("P3", [("b < 0", False), ("b > 50", False), ("x <= 0", True)], {"x": 0, "b": 20}, 0.0),
    P("P4", [("b < 0", False), ("b > 50", False), ("x <= 0", False), (SMALL, True)],
      {"x": 30, "b": 20}, 0.0),
    P("P5", [("b < 0", False), ("b > 50", False), ("x <= 0", False), (SMALL, False)],
      {"x": 1000, "b": 20}, 800.0, symbolic_output="round(x(1 - b/100), 2)"),
]


@symbolic_cases(calculate_max_affordable_payment, MAX_PAY_PATHS, ["x", "b"])
class TestMaxAffordablePayment(unittest.TestCase):
    pass


# US-26 calculate_monthly_repayment(p, r, n)
R_OK = [("p <= 0", False), ("n <= 0", False), ("r < 0", False), ("r > 100", False)]
REPAYMENT_PATHS = [
    P("P1", [("p <= 0", True)], {"p": 0, "r": 5, "n": 12}, ValueError),
    P("P2", [("p <= 0", False), ("n <= 0", True)], {"p": 1000, "r": 5, "n": 0}, ValueError),
    P("P3", R_OK[:2] + [("r < 0", True)], {"p": 1000, "r": -1, "n": 12}, ValueError),
    P("P4", R_OK[:3] + [("r > 100", True)], {"p": 1000, "r": 101, "n": 12}, ValueError),
    P("P5", R_OK + [("r == 0", True)], {"p": 1200, "r": 0, "n": 12}, 100.0,
      symbolic_output="round(p / n, 2)"),
    P("P6", R_OK + [("r == 0", False)], {"p": 10000, "r": 5.9, "n": 48}, 234.39,
      symbolic_output="p*(r/1200) / (1 - (1+r/1200)^-n)"),
]


@symbolic_cases(calculate_monthly_repayment, REPAYMENT_PATHS, ["p", "r", "n"])
class TestMonthlyRepayment(unittest.TestCase):
    pass


# US-27 assess_affordability(q, a, t)
Q_OK = [("q <= 0", False), ("a < 0", False), ("t < 0", False), ("t >= 0.60", False)]
AFFORD_PATHS = [
    P("P1", [("q <= 0", True)], {"q": 0, "a": 100, "t": 0.1}, ValueError),
    P("P2", [("q <= 0", False), ("a < 0", True)], {"q": 1, "a": -1, "t": 0.1}, ValueError),
    P("P3", Q_OK[:2] + [("t < 0", True)], {"q": 1, "a": 100, "t": -0.1}, ValueError),
    P("P4", Q_OK[:3] + [("t >= 0.60", True)], {"q": 1, "a": 100, "t": 0.7}, "UNAFFORDABLE"),
    P("P5", Q_OK + [("q <= a * 0.8", True), ("t < 0.35", True)], {"q": 50, "a": 100, "t": 0.1},
      "AFFORDABLE"),
    P("P6", Q_OK + [("q <= a * 0.8", True), ("t < 0.35", False), ("q <= a", True)],
      {"q": 50, "a": 100, "t": 0.5}, "STRETCHED"),
    X("X1", Q_OK + [("q <= a * 0.8", True), ("t < 0.35", False), ("q <= a", False)],
      "q <= 0.8a with a >= 0 always gives q <= a"),
    P("P7", Q_OK + [("q <= a * 0.8", False), ("q <= a", True)], {"q": 90, "a": 100, "t": 0.1},
      "STRETCHED"),
    P("P8", Q_OK + [("q <= a * 0.8", False), ("q <= a", False)], {"q": 110, "a": 100, "t": 0.1},
      "UNAFFORDABLE"),
]


@symbolic_cases(assess_affordability, AFFORD_PATHS, ["q", "a", "t"])
class TestAssessAffordability(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
