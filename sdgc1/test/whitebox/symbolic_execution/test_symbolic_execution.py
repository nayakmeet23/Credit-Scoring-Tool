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


# US-30 determine_interest_rate(b, m, t)
RATE_HELPERS = {"BASE": BASE_RATES}
R_START = [("b == 'VERY_POOR'", False), ("b not in BASE", False), ("m < 1000", False),
           ("m > 50000", False), ("t < 12", False), ("t > 84", False)]
RATE_PATHS = [
    P("P1", [("b == 'VERY_POOR'", True)], {"b": "VERY_POOR", "m": 5000, "t": 24}, None),
    P("P2", R_START[:1] + [("b not in BASE", True)], {"b": "BEST", "m": 5000, "t": 24}, ValueError),
    P("P3", R_START[:2] + [("m < 1000", True)], {"b": "GOOD", "m": 999, "t": 24}, ValueError),
    P("P4", R_START[:3] + [("m > 50000", True)], {"b": "GOOD", "m": 50001, "t": 24}, ValueError),
    P("P5", R_START[:4] + [("t < 12", True)], {"b": "GOOD", "m": 5000, "t": 11}, ValueError),
    P("P6", R_START[:5] + [("t > 84", True)], {"b": "GOOD", "m": 5000, "t": 85}, ValueError),
]
_amount_groups = [([("m < 5000", True)], 4000, "+ 2.0"),
                  ([("m < 5000", False), ("m >= 25000", True)], 30000, "- 0.5"),
                  ([("m < 5000", False), ("m >= 25000", False)], 10000, "")]
_rates = {(4000, 24): 10.9, (4000, 72): 11.9, (30000, 24): 8.4, (30000, 72): 9.4,
          (10000, 24): 8.9, (10000, 72): 9.9}
_number = 7
for _conds, _amount, _adj in _amount_groups:
    for _long in (True, False):
        _term = 72 if _long else 24
        RATE_PATHS.append(P("P{}".format(_number), R_START + _conds + [("t > 60", _long)],
                            {"b": "GOOD", "m": _amount, "t": _term}, _rates[(_amount, _term)],
                            symbolic_output="BASE[b] {}{}".format(_adj, " + 1.0" if _long else "")))
        _number += 1


@symbolic_cases(determine_interest_rate, RATE_PATHS, ["b", "m", "t"], RATE_HELPERS)
class TestInterestRate(unittest.TestCase):
    pass


# US-31 make_lending_decision(x, a, k, d)
D_START = [("x < 0", False), ("x > 999", False), ("k == 'BLOCK'", False),
           ("d == 'SEVERE'", False), ("a == 'UNAFFORDABLE'", False)]


def _dec(x, a="AFFORDABLE", k="CLEAR", d="CLEAN"):
    return {"x": x, "a": a, "k": k, "d": d}


DECISION_PATHS = [
    P("P1", [("x < 0", True)], _dec(-1), ValueError),
    P("P2", [("x < 0", False), ("x > 999", True)], _dec(1000), ValueError),
    P("P3", D_START[:2] + [("k == 'BLOCK'", True)], _dec(900, k="BLOCK"), "DECLINE"),
    P("P4", D_START[:3] + [("d == 'SEVERE'", True)], _dec(900, d="SEVERE"), "DECLINE"),
    P("P5", D_START[:4] + [("a == 'UNAFFORDABLE'", True)], _dec(900, a="UNAFFORDABLE"), "DECLINE"),
    P("P6", D_START + [("x >= 721", True), ("a == 'AFFORDABLE'", True), ("k == 'CLEAR'", True)],
      _dec(900), "APPROVE"),
    P("P7", D_START + [("x >= 721", True), ("a == 'AFFORDABLE'", True), ("k == 'CLEAR'", False),
                       ("x >= 561", True)], _dec(900, k="HIGH_RISK"), "REFER"),
    X("X1", D_START + [("x >= 721", True), ("a == 'AFFORDABLE'", True), ("k == 'CLEAR'", False),
                       ("x >= 561", False)], "x >= 721 contradicts x < 561"),
    P("P8", D_START + [("x >= 721", True), ("a == 'AFFORDABLE'", False), ("x >= 561", True)],
      _dec(900, a="STRETCHED"), "REFER"),
    X("X2", D_START + [("x >= 721", True), ("a == 'AFFORDABLE'", False), ("x >= 561", False)],
      "x >= 721 contradicts x < 561"),
    P("P9", D_START + [("x >= 721", False), ("x >= 561", True)], _dec(650), "REFER"),
    P("P10", D_START + [("x >= 721", False), ("x >= 561", False)], _dec(450), "DECLINE"),
]


@symbolic_cases(make_lending_decision, DECISION_PATHS, ["x", "a", "k", "d"])
class TestLendingDecision(unittest.TestCase):
    pass


# US-32 calculate_max_loan_amount(b, i, d)
LOAN_HELPERS = {"M": LOAN_MULTIPLIERS}
L_START = [("i < 0", False), ("d < 0", False), ("b == 'VERY_POOR'", False), ("b not in M", False)]
LOAN_PATHS = [
    P("P1", [("i < 0", True)], {"b": "GOOD", "i": -1, "d": 0}, ValueError),
    P("P2", [("i < 0", False), ("d < 0", True)], {"b": "GOOD", "i": 0, "d": -1}, ValueError),
    P("P3", L_START[:2] + [("b == 'VERY_POOR'", True)], {"b": "VERY_POOR", "i": 30000, "d": 0}, 0),
    P("P4", L_START[:3] + [("b not in M", True)], {"b": "TOP", "i": 30000, "d": 0}, ValueError),
    P("P5", L_START + [("i * M[b] - d < 1000", True)], {"b": "POOR", "i": 6000, "d": 0}, 0),
    P("P6", L_START + [("i * M[b] - d < 1000", False), ("i * M[b] - d > 50000", True)],
      {"b": "GOOD", "i": 150000, "d": 0}, 50000),
    P("P7", L_START + [("i * M[b] - d < 1000", False), ("i * M[b] - d > 50000", False)],
      {"b": "GOOD", "i": 30000, "d": 2550}, 10900, symbolic_output="floor((i*M[b] - d)/100)*100"),
]


@symbolic_cases(calculate_max_loan_amount, LOAN_PATHS, ["b", "i", "d"], LOAN_HELPERS)
class TestMaxLoanAmount(unittest.TestCase):
    pass


# US-33 apply_manual_override(s, o, l, r)
OVR_HELPERS = {"DECISIONS": DECISIONS}
REASON = "Customer provided extra documents"
O_START = [("s not in DECISIONS", False), ("o not in DECISIONS", False), ("l < 1", False),
           ("l > 3", False), ("not r", False), ("len(r.strip()) < 10", False)]
DIFF = O_START + [("o == s", False)]


def _ovr(s, o, l, r=REASON):
    return {"s": s, "o": o, "l": l, "r": r}


OVERRIDE_PATHS = [
    P("P1", O_START[:0] + [("s not in DECISIONS", True)], _ovr("X", "APPROVE", 2), ValueError),
    P("P2", O_START[:1] + [("o not in DECISIONS", True)], _ovr("REFER", "X", 2), ValueError),
    P("P3", O_START[:2] + [("l < 1", True)], _ovr("REFER", "APPROVE", 0), ValueError),
    P("P4", O_START[:3] + [("l > 3", True)], _ovr("REFER", "APPROVE", 4), ValueError),
    P("P5", O_START[:4] + [("not r", True)], _ovr("REFER", "APPROVE", 2, ""), ValueError),
    P("P6", O_START[:5] + [("len(r.strip()) < 10", True)], _ovr("REFER", "APPROVE", 2, "short"),
      ValueError),
    P("P7", O_START + [("o == s", True)], _ovr("REFER", "REFER", 1), "REFER",
      symbolic_output="s"),
    P("P8", DIFF + [("s == 'DECLINE'", True), ("o == 'APPROVE'", True), ("l < 3", True)],
      _ovr("DECLINE", "APPROVE", 2), PermissionError),
    P("P9", DIFF + [("s == 'DECLINE'", True), ("o == 'APPROVE'", True), ("l < 3", False),
                    ("l < 2", False)], _ovr("DECLINE", "APPROVE", 3), "APPROVE",
      symbolic_output="o"),
    X("X1", DIFF + [("s == 'DECLINE'", True), ("o == 'APPROVE'", True), ("l < 3", False),
                    ("l < 2", True)], "l >= 3 contradicts l < 2"),
    P("P10", DIFF + [("s == 'DECLINE'", True), ("o == 'APPROVE'", False), ("l < 2", True)],
      _ovr("DECLINE", "REFER", 1), PermissionError),
    P("P11", DIFF + [("s == 'DECLINE'", True), ("o == 'APPROVE'", False), ("l < 2", False)],
      _ovr("DECLINE", "REFER", 2), "REFER", symbolic_output="o"),
    P("P12", DIFF + [("s == 'DECLINE'", False), ("l < 2", True)], _ovr("APPROVE", "DECLINE", 1),
      PermissionError),
    P("P13", DIFF + [("s == 'DECLINE'", False), ("l < 2", False)], _ovr("APPROVE", "DECLINE", 3),
      "DECLINE", symbolic_output="o"),
]


@symbolic_cases(apply_manual_override, OVERRIDE_PATHS, ["s", "o", "l", "r"], OVR_HELPERS)
class TestManualOverride(unittest.TestCase):
    pass


# US-34 generate_decline_reasons(x, t, d) - 3 independent forks, 8 paths
LOW, HIGH, ADVERSE = "x < 561", "t >= 0.45", "d in ('RECENT', 'SEVERE')"
REASON_PATHS = []
_number = 1
for _low in (True, False):
    for _high in (True, False):
        for _adv in (True, False):
            _expected = [code for code, fired in [("LOW_CREDIT_SCORE", _low),
                                                  ("HIGH_DEBT_TO_INCOME", _high),
                                                  ("ADVERSE_CREDIT_HISTORY", _adv)] if fired]
            REASON_PATHS.append(P(
                "P{}".format(_number), [(LOW, _low), (HIGH, _high), (ADVERSE, _adv)],
                {"x": 500 if _low else 600, "t": 0.5 if _high else 0.3,
                 "d": "RECENT" if _adv else "CLEAN"},
                _expected or ["POLICY_RULES"],
                symbolic_output=("[" + ", ".join(c.split("_")[0] for c in _expected) + "]")
                if _expected else "['POLICY_RULES']"))
            _number += 1


@symbolic_cases(generate_decline_reasons, REASON_PATHS, ["x", "t", "d"])
class TestDeclineReasons(unittest.TestCase):
    pass


# US-35 format_credit_report(n, x, b, d, r)
REP_HELPERS = {"DECISIONS": DECISIONS}
HEADER = "CREDIT ASSESSMENT REPORT\nApplicant: Tom Li\nScore: 741 / 999 (GOOD)\n"


def _rep(d, r=None, n="Tom Li"):
    return {"n": n, "x": 741, "b": "GOOD", "d": d, "r": r}


REPORT_PATHS = [
    P("P1", [("not n", True)], _rep("APPROVE", 9.9, ""), ValueError),
    P("P2", [("not n", False), ("d not in DECISIONS", True)], _rep("HOLD"), ValueError),
    P("P3", [("not n", False), ("d not in DECISIONS", False), ("d == 'APPROVE'", True),
             ("r is None", True)], _rep("APPROVE"), ValueError),
    P("P4", [("not n", False), ("d not in DECISIONS", False), ("d == 'APPROVE'", True),
             ("r is None", False)], _rep("APPROVE", 10.9),
      HEADER + "Decision: APPROVED at 10.9% APR", symbolic_output="header + APPROVED at r"),
    P("P5", [("not n", False), ("d not in DECISIONS", False), ("d == 'APPROVE'", False),
             ("d == 'REFER'", True)], _rep("REFER"),
      HEADER + "Decision: REFERRED for manual underwriting", symbolic_output="header + REFERRED"),
    P("P6", [("not n", False), ("d not in DECISIONS", False), ("d == 'APPROVE'", False),
             ("d == 'REFER'", False)], _rep("DECLINE"), HEADER + "Decision: DECLINED",
      symbolic_output="header + DECLINED"),
]


@symbolic_cases(format_credit_report, REPORT_PATHS, ["n", "x", "b", "d", "r"], REP_HELPERS)
class TestCreditReport(unittest.TestCase):
    pass


# US-36 calculate_portfolio_statistics(R) - loop unrolled to 2 iterations
EMPTY, A0, MORE, END = "not R", "R[0]['decision'] == 'APPROVE'", "len(R) >= 2", "len(R) >= 3"
LT, GT, A1 = "R[1]['score'] < R[0]['score']", "R[1]['score'] > R[0]['score']", \
    "R[1]['decision'] == 'APPROVE'"


def _results(first, second=None):
    items = [{"score": first[0], "decision": first[1]}]
    if second:
        items.append({"score": second[0], "decision": second[1]})
    return {"R": items}


def _stats(scores, approved):
    return {"count": len(scores), "average_score": round(sum(scores) / len(scores), 1),
            "lowest_score": min(scores), "highest_score": max(scores),
            "approval_rate": round(approved / len(scores), 3)}


PORTFOLIO_PATHS = [P("P1", [(EMPTY, True)], {"R": []}, ValueError)]
_number = 2
for _a0 in (True, False):
    _d0 = "APPROVE" if _a0 else "REFER"
    PORTFOLIO_PATHS.append(P("P{}".format(_number), [(EMPTY, False), (A0, _a0), (MORE, False)],
                             _results((700, _d0)), _stats([700], int(_a0))))
    _number += 1
for _a0 in (True, False):
    _d0 = "APPROVE" if _a0 else "REFER"
    _prefix = [(EMPTY, False), (A0, _a0), (MORE, True)]
    for _order, _second, _conds in [("lower", 500, [(LT, True), (GT, False)]),
                                    ("higher", 900, [(LT, False), (GT, True)]),
                                    ("equal", 700, [(LT, False), (GT, False)])]:
        for _a1 in (True, False):
            _d1 = "APPROVE" if _a1 else "DECLINE"
            PORTFOLIO_PATHS.append(P(
                "P{}".format(_number), _prefix + _conds + [(A1, _a1), (END, False)],
                _results((700, _d0), (_second, _d1)), _stats([700, _second], int(_a0) + int(_a1))))
            _number += 1
    PORTFOLIO_PATHS.append(X("X{}".format(1 if _a0 else 2), _prefix + [(LT, True), (GT, True)],
                             "R[1] < R[0] contradicts R[1] > R[0]"))


@symbolic_cases(calculate_portfolio_statistics, PORTFOLIO_PATHS, ["R"])
class TestPortfolioStatistics(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
