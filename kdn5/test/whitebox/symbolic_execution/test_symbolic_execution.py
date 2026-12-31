"""Research component - Symbolic Execution.
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Every input is replaced by a symbol (short names are used, e.g. o = on-time
payments). Executing the function symbolically forks at each branch and
adds the predicate to the path condition (PC). Each leaf of the tree is one
SymbolicPath with its PC, a concrete solution of the PC and the expected
result. Contradictory PCs are kept as INFEASIBLE leaves (X1, X2, ...) to
show where the tree is pruned. Assignments are substituted into later
predicates (e.g. the floor check in US-18 uses the symbolic score S).
Trees: docs/symbolic_trees/kdn5/. Tool: unittest + test_support.symbolic.
"""

import unittest

from credit_scoring.credit_history import CreditHistoryScorer
assess_default_record = CreditHistoryScorer.assess_default_record
calculate_account_mix_score = CreditHistoryScorer.calculate_account_mix_score
calculate_credit_history_score = CreditHistoryScorer.calculate_credit_history_score
calculate_credit_utilisation = CreditHistoryScorer.calculate_credit_utilisation
calculate_enquiry_penalty = CreditHistoryScorer.calculate_enquiry_penalty
calculate_payment_history_score = CreditHistoryScorer.calculate_payment_history_score
check_bankruptcy_status = CreditHistoryScorer.check_bankruptcy_status
score_credit_history_length = CreditHistoryScorer.score_credit_history_length
score_credit_utilisation = CreditHistoryScorer.score_credit_utilisation
from test_support.symbolic import SymbolicPath as P
from test_support.symbolic import symbolic_cases


SYMBOL_LEGEND = {
    "calculate_payment_history_score": "o = on_time_payments, l = late_payments, m = missed_payments",
    "calculate_credit_utilisation": "b = total_balance, k = total_limit",
    "score_credit_utilisation": "u = utilisation",
    "score_credit_history_length": "o = oldest_account_months, a = average_account_months",
    "calculate_enquiry_penalty": "h = hard_searches_6m, t = months_since_last_search",
    "assess_default_record": "d = defaults_count, m = months_since_last_adverse, ccj = has_ccj",
    "check_bankruptcy_status": "b = is_bankrupt, s = is_discharged, y = years_since_discharge",
    "calculate_account_mix_score": "c = credit_cards, n = loans, g = mortgages",
    "calculate_credit_history_score": ("p = payment_score, u = utilisation_score, "
                                       "l = length_score, e = enquiry_penalty, "
                                       "cat = default_category"),
}


def X(path_id, conditions, note):
    """An infeasible leaf of the tree."""
    return P(path_id, conditions, None, None, feasible=False, note=note)


# US-10 symbols: o = on-time, l = late, m = missed payments
NEG_O, NEG_L, NEG_M = "o < 0", "l < 0", "m < 0"
EMPTY = "o + l + m == 0"
BELOW = "100.0 * o / (o + l + m) - 5 * l - 15 * m < 0"
OK10 = [(NEG_O, False), (NEG_L, False), (NEG_M, False), (EMPTY, False)]
PAYMENT_PATHS = [
    P("P1", [(NEG_O, True)], {"o": -1, "l": 0, "m": 0}, ValueError),
    P("P2", [(NEG_O, False), (NEG_L, True)], {"o": 1, "l": -1, "m": 0}, ValueError),
    P("P3", [(NEG_O, False), (NEG_L, False), (NEG_M, True)], {"o": 1, "l": 0, "m": -1}, ValueError),
    P("P4", [(NEG_O, False), (NEG_L, False), (NEG_M, False), (EMPTY, True)],
      {"o": 0, "l": 0, "m": 0}, 50),
    P("P5", OK10 + [(BELOW, True)], {"o": 1, "l": 0, "m": 3}, 0),
    P("P6", OK10 + [(BELOW, False)], {"o": 10, "l": 1, "m": 0}, 85.9,
      symbolic_output="round(100o/(o+l+m) - 5l - 15m, 1)"),
]


@symbolic_cases(calculate_payment_history_score, PAYMENT_PATHS, ["o", "l", "m"])
class TestPaymentHistoryScore(unittest.TestCase):
    pass


# US-11 symbols: b = balance, k = limit
UTIL_PATHS = [
    P("P1", [("b < 0", True)], {"b": -1, "k": 10}, ValueError),
    P("P2", [("b < 0", False), ("k < 0", True)], {"b": 1, "k": -10}, ValueError),
    P("P3", [("b < 0", False), ("k < 0", False), ("k == 0", True), ("b > 0", True)],
      {"b": 1, "k": 0}, ValueError),
    P("P4", [("b < 0", False), ("k < 0", False), ("k == 0", True), ("b > 0", False)],
      {"b": 0, "k": 0}, 0.0),
    P("P5", [("b < 0", False), ("k < 0", False), ("k == 0", False)], {"b": 25, "k": 100}, 0.25,
      symbolic_output="round(b / k, 4)"),
]


@symbolic_cases(calculate_credit_utilisation, UTIL_PATHS, ["b", "k"])
class TestCreditUtilisation(unittest.TestCase):
    pass


# US-12 symbol: u = utilisation
BANDS = ["u <= 0.10", "u <= 0.30", "u <= 0.50", "u <= 0.75", "u <= 1.00"]
SCORE_UTIL_PATHS = [P("P1", [("u < 0", True)], {"u": -0.1}, ValueError)]
for index, (points, value) in enumerate([(100, 0.05), (80, 0.2), (60, 0.4), (30, 0.6),
                                         (10, 0.9)]):
    SCORE_UTIL_PATHS.append(P(
        "P{}".format(index + 2),
        [("u < 0", False)] + [(band, False) for band in BANDS[:index]] + [(BANDS[index], True)],
        {"u": value}, points))
SCORE_UTIL_PATHS.append(P("P7", [("u < 0", False)] + [(band, False) for band in BANDS],
                          {"u": 1.2}, 0))


@symbolic_cases(score_credit_utilisation, SCORE_UTIL_PATHS, ["u"])
class TestScoreCreditUtilisation(unittest.TestCase):
    pass


# US-13 symbols: o = oldest account months, a = average account months
LEN_START = [("o < 0", False), ("a < 0", False), ("a > o", False), ("o < 6", False)]
LEN_BANDS = [("o >= 120", 100), ("o >= 60", 75), ("o >= 24", 50), (None, 25)]
LENGTH_PATHS = [
    P("P1", [("o < 0", True)], {"o": -1, "a": 0}, ValueError),
    P("P2", [("o < 0", False), ("a < 0", True)], {"o": 10, "a": -1}, ValueError),
    P("P3", [("o < 0", False), ("a < 0", False), ("a > o", True)], {"o": 10, "a": 11}, ValueError),
    P("P4", [("o < 0", False), ("a < 0", False), ("a > o", False), ("o < 6", True)],
      {"o": 4, "a": 2}, 0),
]
_samples = {100: (150, 150), 75: (80, 80), 50: (30, 30), 25: (18, 18)}
for band_index, (predicate, points) in enumerate(LEN_BANDS):
    prefix = list(LEN_START) + [(p, False) for p, _ in LEN_BANDS[:band_index]]
    if predicate:
        prefix.append((predicate, True))
    oldest, _ = _samples[points]
    LENGTH_PATHS.append(P("P{}".format(5 + 2 * band_index), prefix + [("a < 12", True)],
                          {"o": oldest, "a": 6}, points - 15,
                          symbolic_output="{} - 15".format(points)))
    LENGTH_PATHS.append(P("P{}".format(6 + 2 * band_index), prefix + [("a < 12", False)],
                          {"o": oldest, "a": 12}, points, symbolic_output=str(points)))


@symbolic_cases(score_credit_history_length, LENGTH_PATHS, ["o", "a"])
class TestScoreCreditHistoryLength(unittest.TestCase):
    pass


# US-14 symbols: h = hard searches, t = months since last search
ENQ_OK = [("h < 0", False), ("t < 0", False), ("h == 0", False)]
ENQUIRY_PATHS = [
    P("P1", [("h < 0", True)], {"h": -1, "t": 0}, ValueError),
    P("P2", [("h < 0", False), ("t < 0", True)], {"h": 1, "t": -1}, ValueError),
    P("P3", [("h < 0", False), ("t < 0", False), ("h == 0", True)], {"h": 0, "t": 4}, 0),
    P("P4", ENQ_OK + [("h <= 5", True), ("t >= 3", True)], {"h": 4, "t": 3}, 20,
      symbolic_output="(10h) // 2"),
    P("P5", ENQ_OK + [("h <= 5", True), ("t >= 3", False)], {"h": 4, "t": 1}, 40,
      symbolic_output="10h"),
    P("P6", ENQ_OK + [("h <= 5", False), ("t >= 3", True)], {"h": 9, "t": 3}, 25,
      symbolic_output="50 // 2"),
    P("P7", ENQ_OK + [("h <= 5", False), ("t >= 3", False)], {"h": 9, "t": 0}, 50,
      symbolic_output="50"),
]


@symbolic_cases(calculate_enquiry_penalty, ENQUIRY_PATHS, ["h", "t"])
class TestEnquiryPenalty(unittest.TestCase):
    pass


# US-15 symbols: d = defaults, m = months since last adverse event, ccj = has CCJ
D_OK = [("d < 0", False), ("m < 0", False)]
ZERO_CCJ = D_OK + [("d == 0", True), ("not ccj", False)]
SOME = D_OK + [("d == 0", False)]
DEFAULT_PATHS = [
    P("P1", [("d < 0", True)], {"d": -1, "m": 0, "ccj": False}, ValueError),
    P("P2", [("d < 0", False), ("m < 0", True)], {"d": 0, "m": -1, "ccj": False}, ValueError),
    P("P3", D_OK + [("d == 0", True), ("not ccj", True)], {"d": 0, "m": 5, "ccj": False}, "CLEAN"),
    X("X1", ZERO_CCJ + [("ccj", False)], "'not ccj' is False, so ccj cannot be False"),
    P("P4", ZERO_CCJ + [("ccj", True), ("m < 72", True)], {"d": 0, "m": 30, "ccj": True},
      "SEVERE"),
    X("X2", ZERO_CCJ + [("ccj", True), ("m < 72", False), ("d >= 3", True)],
      "d == 0 contradicts d >= 3"),
    X("X3", ZERO_CCJ + [("ccj", True), ("m < 72", False), ("d >= 3", False), ("m < 12", True)],
      "m >= 72 contradicts m < 12"),
    P("P5", ZERO_CCJ + [("ccj", True), ("m < 72", False), ("d >= 3", False), ("m < 12", False)],
      {"d": 0, "m": 80, "ccj": True}, "HISTORIC"),
    P("P6", SOME + [("ccj", True), ("m < 72", True)], {"d": 1, "m": 30, "ccj": True}, "SEVERE"),
    P("P7", SOME + [("ccj", True), ("m < 72", False), ("d >= 3", True)],
      {"d": 3, "m": 80, "ccj": True}, "RECENT"),
    X("X4", SOME + [("ccj", True), ("m < 72", False), ("d >= 3", False), ("m < 12", True)],
      "m >= 72 contradicts m < 12"),
    P("P8", SOME + [("ccj", True), ("m < 72", False), ("d >= 3", False), ("m < 12", False)],
      {"d": 2, "m": 80, "ccj": True}, "HISTORIC"),
    P("P9", SOME + [("ccj", False), ("d >= 3", True)], {"d": 4, "m": 30, "ccj": False}, "RECENT"),
    P("P10", SOME + [("ccj", False), ("d >= 3", False), ("m < 12", True)],
      {"d": 1, "m": 6, "ccj": False}, "RECENT"),
    P("P11", SOME + [("ccj", False), ("d >= 3", False), ("m < 12", False)],
      {"d": 1, "m": 30, "ccj": False}, "HISTORIC"),
]


@symbolic_cases(assess_default_record, DEFAULT_PATHS, ["d", "m", "ccj"])
class TestAssessDefaultRecord(unittest.TestCase):
    pass


# US-16 symbols: b = is bankrupt, s = is discharged, y = years since discharge
Y_OK = [("y < 0", False)]
DISCHARGED_BANKRUPT = Y_OK + [("s", True), ("not b", False)]
NOT_DISCHARGED = Y_OK + [("s", False)]
BANKRUPTCY_PATHS = [
    P("P1", [("y < 0", True)], {"b": True, "s": True, "y": -1}, ValueError),
    P("P2", Y_OK + [("s", True), ("not b", True)], {"b": False, "s": True, "y": 0}, ValueError),
    X("X1", DISCHARGED_BANKRUPT + [("not b", True)], "'not b' was already False"),
    X("X2", DISCHARGED_BANKRUPT + [("not b", False), ("not s", True)], "s is True"),
    P("P3", DISCHARGED_BANKRUPT + [("not b", False), ("not s", False), ("y < 6", True)],
      {"b": True, "s": True, "y": 2}, "HIGH_RISK"),
    P("P4", DISCHARGED_BANKRUPT + [("not b", False), ("not s", False), ("y < 6", False)],
      {"b": True, "s": True, "y": 7}, "CLEAR"),
    P("P5", NOT_DISCHARGED + [("not b", True)], {"b": False, "s": False, "y": 0}, "CLEAR"),
    P("P6", NOT_DISCHARGED + [("not b", False), ("not s", True)], {"b": True, "s": False, "y": 0},
      "BLOCK"),
    X("X3", NOT_DISCHARGED + [("not b", False), ("not s", False)], "s is False"),
]


@symbolic_cases(check_bankruptcy_status, BANKRUPTCY_PATHS, ["b", "s", "y"])
class TestCheckBankruptcyStatus(unittest.TestCase):
    pass


# US-17 symbols: c = credit cards, n = loans, g = mortgages
MIX_OK = [("c < 0", False), ("n < 0", False), ("g < 0", False)]
MIX_PATHS = [
    P("P1", [("c < 0", True)], {"c": -1, "n": 0, "g": 0}, ValueError),
    P("P2", [("c < 0", False), ("n < 0", True)], {"c": 0, "n": -1, "g": 0}, ValueError),
    P("P3", [("c < 0", False), ("n < 0", False), ("g < 0", True)], {"c": 0, "n": 0, "g": -1},
      ValueError),
]
for number, (has_c, has_n, has_g) in enumerate(
        [(t1, t2, t3) for t1 in (True, False) for t2 in (True, False) for t3 in (True, False)]):
    held = has_c + has_n + has_g
    MIX_PATHS.append(P(
        "P{}".format(number + 4),
        MIX_OK + [("c > 0", has_c), ("n > 0", has_n), ("g > 0", has_g)],
        {"c": int(has_c), "n": int(has_n), "g": int(has_g)}, (0, 50, 80, 100)[held],
        symbolic_output="table[{}]".format(held)))


@symbolic_cases(calculate_account_mix_score, MIX_PATHS, ["c", "n", "g"])
class TestAccountMixScore(unittest.TestCase):
    pass


# US-18 symbols: p, u, l = factor scores, e = penalty, cat = default category
# S = 0.45p + 0.30u + 0.25l - 0.2e (symbolic value of "score" after the sum)
HISTORY_HELPERS = {"S": lambda p, u, l, e: 0.45 * p + 0.30 * u + 0.25 * l - 0.2 * e}
LOOP = [("p < 0", False), ("p > 100", False), ("u < 0", False), ("u > 100", False),
        ("l < 0", False), ("l > 100", False), ("e < 0", False)]
SCORE = "S(p, u, l, e)"


def _inputs(p, u, l, e, cat):
    return {"p": p, "u": u, "l": l, "e": e, "cat": cat}


HISTORY_PATHS = []
for index, (predicate, values) in enumerate([
        ("p < 0", (-1, 0, 0)), ("p > 100", (101, 0, 0)), ("u < 0", (0, -1, 0)),
        ("u > 100", (0, 101, 0)), ("l < 0", (0, 0, -1)), ("l > 100", (0, 0, 101))]):
    HISTORY_PATHS.append(P("P{}".format(index + 1), LOOP[:index] + [(predicate, True)],
                           _inputs(values[0], values[1], values[2], 0, "CLEAN"), ValueError))
HISTORY_PATHS += [
    P("P7", LOOP[:6] + [("e < 0", True)], _inputs(0, 0, 0, -1, "CLEAN"), ValueError),
    P("P8", LOOP + [("cat == 'SEVERE'", True), (SCORE + " > 20", True), ("20 < 0", False)],
      _inputs(50, 50, 50, 0, "SEVERE"), 20, symbolic_output="20"),
    X("X1", LOOP + [("cat == 'SEVERE'", True), (SCORE + " > 20", True), ("20 < 0", True)],
      "the constant 20 < 0 is always False"),
    P("P9", LOOP + [("cat == 'SEVERE'", True), (SCORE + " > 20", False), (SCORE + " < 0", True)],
      _inputs(0, 0, 0, 10, "SEVERE"), 0),
    P("P10", LOOP + [("cat == 'SEVERE'", True), (SCORE + " > 20", False), (SCORE + " < 0", False)],
      _inputs(20, 20, 20, 0, "SEVERE"), 20.0, symbolic_output="round(S, 1)"),
    P("P11", LOOP + [("cat == 'SEVERE'", False), ("cat == 'RECENT'", True),
                     (SCORE + " - 25 < 0", True)], _inputs(20, 20, 20, 0, "RECENT"), 0),
    P("P12", LOOP + [("cat == 'SEVERE'", False), ("cat == 'RECENT'", True),
                     (SCORE + " - 25 < 0", False)], _inputs(60, 60, 60, 0, "RECENT"), 35.0,
      symbolic_output="round(S - 25, 1)"),
    P("P13", LOOP + [("cat == 'SEVERE'", False), ("cat == 'RECENT'", False),
                     ("cat == 'HISTORIC'", True), (SCORE + " - 10 < 0", True)],
      _inputs(5, 5, 5, 0, "HISTORIC"), 0),
    P("P14", LOOP + [("cat == 'SEVERE'", False), ("cat == 'RECENT'", False),
                     ("cat == 'HISTORIC'", True), (SCORE + " - 10 < 0", False)],
      _inputs(60, 60, 60, 0, "HISTORIC"), 50.0, symbolic_output="round(S - 10, 1)"),
    P("P15", LOOP + [("cat == 'SEVERE'", False), ("cat == 'RECENT'", False),
                     ("cat == 'HISTORIC'", False), ("cat != 'CLEAN'", True)],
      _inputs(60, 60, 60, 0, "OTHER"), ValueError),
    P("P16", LOOP + [("cat == 'SEVERE'", False), ("cat == 'RECENT'", False),
                     ("cat == 'HISTORIC'", False), ("cat != 'CLEAN'", False), (SCORE + " < 0", True)],
      _inputs(0, 0, 0, 5, "CLEAN"), 0),
    P("P17", LOOP + [("cat == 'SEVERE'", False), ("cat == 'RECENT'", False),
                     ("cat == 'HISTORIC'", False), ("cat != 'CLEAN'", False),
                     (SCORE + " < 0", False)], _inputs(60, 60, 60, 0, "CLEAN"), 60.0,
      symbolic_output="round(S, 1)"),
]


@symbolic_cases(calculate_credit_history_score, HISTORY_PATHS, ["p", "u", "l", "e", "cat"],
                HISTORY_HELPERS)
class TestCreditHistoryScore(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
