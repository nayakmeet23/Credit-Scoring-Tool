"""Research component - Symbolic Execution.
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Inputs are replaced by symbols (see SYMBOL_LEGEND). Every branch forks the
execution and adds its predicate to the path condition (PC). Only branches
on SYMBOLIC values fork: in US-34 the final "if not reasons" depends on a
list built along the path, so it is already concrete and does not fork; in
US-36 "lowest is None" is concretely True in the first loop iteration.
Loops are unrolled up to 2 iterations. Contradictory PCs are kept as
INFEASIBLE leaves (X1, X2, ...). Trees: docs/symbolic_trees/sdgc1/.
Tool: unittest + test_support.symbolic.
"""

import unittest

from credit_scoring.decision import LendingDecisionEngine, BASE_RATES, DECISIONS, LOAN_MULTIPLIERS
apply_manual_override = LendingDecisionEngine.apply_manual_override
assign_risk_band = LendingDecisionEngine.assign_risk_band
calculate_max_loan_amount = LendingDecisionEngine.calculate_max_loan_amount
calculate_overall_score = LendingDecisionEngine.calculate_overall_score
calculate_portfolio_statistics = LendingDecisionEngine.calculate_portfolio_statistics
determine_interest_rate = LendingDecisionEngine.determine_interest_rate
format_credit_report = LendingDecisionEngine.format_credit_report
generate_decline_reasons = LendingDecisionEngine.generate_decline_reasons
make_lending_decision = LendingDecisionEngine.make_lending_decision
from test_support.symbolic import SymbolicPath as P
from test_support.symbolic import symbolic_cases

SYMBOL_LEGEND = {
    "calculate_overall_score": ("h = credit_history_score, a = affordability_score, "
                                "s = stability_score, W = 0.5h + 0.3a + 0.2s"),
    "assign_risk_band": "x = score",
    "determine_interest_rate": "b = risk_band, m = loan_amount, t = term_months",
    "make_lending_decision": ("x = score, a = affordability_status, k = bankruptcy_status, "
                              "d = default_category"),
    "calculate_max_loan_amount": "b = risk_band, i = annual_income, d = existing_unsecured_debt",
    "apply_manual_override": ("s = system_decision, o = override_decision, "
                              "l = underwriter_level, r = reason"),
    "generate_decline_reasons": "x = score, t = dti, d = default_category",
    "format_credit_report": ("n = applicant_name, x = score, b = risk_band, d = decision, "
                             "r = interest_rate"),
    "calculate_portfolio_statistics": "R = results (list of {score, decision})",
}


def X(path_id, conditions, note):
    """An infeasible leaf of the tree."""
    return P(path_id, conditions, None, None, feasible=False, note=note)


# US-28 calculate_overall_score(h, a, s)
OVERALL_HELPERS = {"W": lambda h, a, s: 0.5 * h + 0.3 * a + 0.2 * s}
CHECKS = [("h < 0", (-1, 0, 0)), ("h > 100", (101, 0, 0)), ("a < 0", (0, -1, 0)),
          ("a > 100", (0, 101, 0)), ("s < 0", (0, 0, -1)), ("s > 100", (0, 0, 101))]
LOOP_OK = [(predicate, False) for predicate, _ in CHECKS]
OVERALL_PATHS = []
for _n, (_pred, (_h, _a, _s)) in enumerate(CHECKS):
    OVERALL_PATHS.append(P("P{}".format(_n + 1), LOOP_OK[:_n] + [(_pred, True)],
                           {"h": _h, "a": _a, "s": _s}, ValueError))
OVERALL_PATHS += [
    P("P7", LOOP_OK + [("h < 20", True), ("W(h, a, s) > 40", True)], {"h": 10, "a": 100, "s": 100},
      400, symbolic_output="round(40 * 9.99)"),
    P("P8", LOOP_OK + [("h < 20", True), ("W(h, a, s) > 40", False)], {"h": 10, "a": 10, "s": 10},
      100, symbolic_output="round(W * 9.99)"),
    P("P9", LOOP_OK + [("h < 20", False)], {"h": 70, "a": 70, "s": 70}, 699,
      symbolic_output="round(W * 9.99)"),
]


@symbolic_cases(calculate_overall_score, OVERALL_PATHS, ["h", "a", "s"], OVERALL_HELPERS)
class TestOverallScore(unittest.TestCase):
    pass


# US-29 assign_risk_band(x)
RB = ["x >= 881", "x >= 721", "x >= 561", "x >= 421"]
BAND_PATHS = [
    P("P1", [("x < 0", True)], {"x": -1}, ValueError),
    P("P2", [("x < 0", False), ("x > 999", True)], {"x": 1000}, ValueError),
]
for _n, (_band, _value) in enumerate([("EXCELLENT", 900), ("GOOD", 800), ("FAIR", 600),
                                      ("POOR", 500)]):
    BAND_PATHS.append(P("P{}".format(_n + 3),
                        [("x < 0", False), ("x > 999", False)] + [(p, False) for p in RB[:_n]]
                        + [(RB[_n], True)], {"x": _value}, _band))
BAND_PATHS.append(P("P7", [("x < 0", False), ("x > 999", False)] + [(p, False) for p in RB],
                    {"x": 300}, "VERY_POOR"))


@symbolic_cases(assign_risk_band, BAND_PATHS, ["x"])
class TestRiskBand(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
