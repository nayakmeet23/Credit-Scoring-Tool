"""Research component - Concolic Testing (concrete + symbolic).
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Each test is one concolic exploration: run a concrete input, record the
path it takes (bytecode trace) and its path condition, negate the last
un-negated predicate (depth-first), solve for the next input and repeat
until all feasible paths are found. explore() fails if a step does not
reach a new path, so a wrong "solver" step is detected automatically.
Infeasible branches (see the symbolic trees) are skipped because the
solver finds no input for them - noted in the step text as "UNSAT".
Tool: unittest + test_support.concolic (sys.settrace) + coverage.py.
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
from test_support.concolic import ConcolicStep as Step
from test_support.concolic import explore


class TestPaymentHistoryScore(unittest.TestCase):
    """US-10: 6 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((20, 1, 0), 90.2, "o,l,m >= 0 & total > 0 & !(score < 0)", "negate score < 0"),
            Step((1, 0, 4), 0, "... & total > 0 & score < 0", "negate total > 0"),
            Step((0, 0, 0), 50, "o,l,m >= 0 & total == 0", "negate m >= 0"),
            Step((0, 0, -1), ValueError, "o >= 0 & l >= 0 & m < 0", "negate l >= 0"),
            Step((0, -1, -1), ValueError, "o >= 0 & l < 0", "negate o >= 0"),
            Step((-1, -1, -1), ValueError, "o < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_payment_history_score, steps), 6)


class TestCreditUtilisation(unittest.TestCase):
    """US-11: 5 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((1200, 4000), 0.3, "b >= 0 & k >= 0 & k != 0", "negate k != 0"),
            Step((1200, 0), ValueError, "... & k == 0 & b > 0", "negate b > 0"),
            Step((0, 0), 0.0, "... & k == 0 & b == 0", "negate k >= 0"),
            Step((0, -5), ValueError, "b >= 0 & k < 0", "negate b >= 0"),
            Step((-5, -5), ValueError, "b < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_credit_utilisation, steps), 5)


class TestScoreCreditUtilisation(unittest.TestCase):
    """US-12: 7 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((0.62,), 30, "u >= 0 & u > .10 & u > .30 & u > .50 & u <= .75", "negate u <= .75"),
            Step((0.8,), 10, "... & u > .75 & u <= 1", "negate u <= 1"),
            Step((1.4,), 0, "... & u > 1", "negate u > .50"),
            Step((0.45,), 60, "... & u > .30 & u <= .50", "negate u > .30"),
            Step((0.12,), 80, "... & u > .10 & u <= .30", "negate u > .10"),
            Step((0.02,), 100, "u >= 0 & u <= .10", "negate u >= 0"),
            Step((-0.02,), ValueError, "u < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, score_credit_utilisation, steps), 7)


class TestScoreCreditHistoryLength(unittest.TestCase):
    """US-13: 12 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((40, 20), 50, "valid & o >= 6 & o < 120 & o < 60 & o >= 24 & a >= 12",
                 "negate a >= 12"),
            Step((40, 5), 35, "... & o >= 24 & a < 12", "negate o >= 24"),
            Step((15, 5), 10, "... & o < 24 & a < 12", "negate a < 12"),
            Step((15, 13), 25, "... & o < 24 & a >= 12", "negate o < 60"),
            Step((90, 13), 75, "... & o >= 60 & a >= 12", "negate a >= 12"),
            Step((90, 3), 60, "... & o >= 60 & a < 12", "negate o < 120"),
            Step((140, 3), 85, "... & o >= 120 & a < 12", "negate a < 12"),
            Step((140, 40), 100, "... & o >= 120 & a >= 12", "negate o >= 6"),
            Step((3, 1), 0, "valid & o < 6", "negate a <= o"),
            Step((3, 4), ValueError, "o, a >= 0 & a > o", "negate a >= 0"),
            Step((3, -4), ValueError, "o >= 0 & a < 0", "negate o >= 0"),
            Step((-3, -4), ValueError, "o < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, score_credit_history_length, steps), 12)


class TestEnquiryPenalty(unittest.TestCase):
    """US-14: 7 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((2, 5), 10, "valid & h > 0 & h <= 5 & t >= 3", "negate t >= 3"),
            Step((2, 1), 20, "... & h <= 5 & t < 3", "negate h <= 5"),
            Step((7, 1), 50, "... & h > 5 & t < 3", "negate t < 3"),
            Step((7, 4), 25, "... & h > 5 & t >= 3", "negate h > 0"),
            Step((0, 4), 0, "valid & h == 0", "negate t >= 0"),
            Step((0, -4), ValueError, "h >= 0 & t < 0", "negate h >= 0"),
            Step((-1, -4), ValueError, "h < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_enquiry_penalty, steps), 7)


class TestAssessDefaultRecord(unittest.TestCase):
    """US-15: 11 feasible paths (4 branches are UNSAT - see tree X1-X4)."""

    def test_concolic_exploration(self):
        steps = [
            Step((1, 30, False), "HISTORIC", "valid & d > 0 & !ccj & d < 3 & m >= 12",
                 "negate m >= 12"),
            Step((1, 5, False), "RECENT", "... & !ccj & d < 3 & m < 12", "negate d < 3"),
            Step((4, 5, False), "RECENT", "... & !ccj & d >= 3", "negate !ccj"),
            Step((4, 5, True), "SEVERE", "valid & d > 0 & ccj & m < 72", "negate m < 72"),
            Step((4, 90, True), "RECENT", "... & ccj & m >= 72 & d >= 3", "negate d >= 3"),
            Step((2, 90, True), "HISTORIC", "... & m >= 72 & d < 3 & m >= 12 (m < 12 UNSAT)",
                 "negate d > 0"),
            Step((0, 90, True), "HISTORIC", "valid & d == 0 & ccj & m >= 72 (d>=3, m<12 UNSAT)",
                 "negate m >= 72"),
            Step((0, 10, True), "SEVERE", "valid & d == 0 & ccj & m < 72", "negate ccj"),
            Step((0, 10, False), "CLEAN", "valid & d == 0 & !ccj", "negate m >= 0"),
            Step((0, -1, False), ValueError, "d >= 0 & m < 0", "negate d >= 0"),
            Step((-1, -1, False), ValueError, "d < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, assess_default_record, steps), 11)


class TestCheckBankruptcyStatus(unittest.TestCase):
    """US-16: 6 feasible paths (3 branches are UNSAT - see tree X1-X3)."""

    def test_concolic_exploration(self):
        steps = [
            Step((True, True, 8), "CLEAR", "y >= 0 & s & b & y >= 6", "negate y >= 6"),
            Step((True, True, 1), "HIGH_RISK", "y >= 0 & s & b & y < 6", "negate b"),
            Step((False, True, 1), ValueError, "y >= 0 & s & !b", "negate s"),
            Step((False, False, 1), "CLEAR", "y >= 0 & !s & !b", "negate !b"),
            Step((True, False, 1), "BLOCK", "y >= 0 & !s & b (s UNSAT here)", "negate y >= 0"),
            Step((True, False, -1), ValueError, "y < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, check_bankruptcy_status, steps), 6)


class TestAccountMixScore(unittest.TestCase):
    """US-17: 11 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((2, 0, 0), 50, "valid & c > 0 & !(n > 0) & !(g > 0)", "negate !(g > 0)"),
            Step((2, 0, 1), 80, "valid & c > 0 & !(n > 0) & g > 0", "negate !(n > 0)"),
            Step((2, 1, 1), 100, "valid & c > 0 & n > 0 & g > 0", "negate g > 0"),
            Step((2, 1, 0), 80, "valid & c > 0 & n > 0 & !(g > 0)", "negate c > 0"),
            Step((0, 1, 0), 50, "valid & !(c > 0) & n > 0 & !(g > 0)", "negate !(g > 0)"),
            Step((0, 1, 1), 80, "valid & !(c > 0) & n > 0 & g > 0", "negate n > 0"),
            Step((0, 0, 1), 50, "valid & !(c > 0) & !(n > 0) & g > 0", "negate g > 0"),
            Step((0, 0, 0), 0, "valid & no accounts", "negate g >= 0"),
            Step((0, 0, -1), ValueError, "c >= 0 & n >= 0 & g < 0", "negate n >= 0"),
            Step((0, -1, -1), ValueError, "c >= 0 & n < 0", "negate c >= 0"),
            Step((-1, -1, -1), ValueError, "c < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_account_mix_score, steps), 11)


class TestCreditHistoryScore(unittest.TestCase):
    """US-18: 17 feasible paths (SEVERE-capped then score < 0 is UNSAT)."""

    def test_concolic_exploration(self):
        steps = [
            Step((70, 60, 50, 10, "CLEAN"), 60.0, "valid & CLEAN & !(S < 0)", "negate !(S < 0)"),
            Step((0, 0, 0, 10, "CLEAN"), 0, "valid & CLEAN & S < 0", "negate cat == CLEAN"),
            Step((0, 0, 0, 10, "GOOD"), ValueError, "valid & cat not in known set",
                 "negate cat != HISTORIC"),
            Step((0, 0, 0, 10, "HISTORIC"), 0, "valid & HISTORIC & S-10 < 0", "negate S-10 < 0"),
            Step((70, 60, 50, 10, "HISTORIC"), 50.0, "valid & HISTORIC & S-10 >= 0",
                 "negate cat != RECENT"),
            Step((70, 60, 50, 10, "RECENT"), 35.0, "valid & RECENT & S-25 >= 0", "negate S-25 >= 0"),
            Step((10, 10, 10, 10, "RECENT"), 0, "valid & RECENT & S-25 < 0", "negate cat != SEVERE"),
            Step((10, 10, 10, 10, "SEVERE"), 8.0, "valid & SEVERE & S <= 20 & S >= 0",
                 "negate S >= 0"),
            Step((0, 0, 0, 10, "SEVERE"), 0, "valid & SEVERE & S <= 20 & S < 0", "negate S <= 20"),
            Step((70, 60, 50, 10, "SEVERE"), 20, "valid & SEVERE & S > 20 (20 < 0 UNSAT)",
                 "negate e >= 0"),
            Step((70, 60, 50, -1, "SEVERE"), ValueError, "factors ok & e < 0", "negate l <= 100"),
            Step((70, 60, 150, 0, "SEVERE"), ValueError, "p, u ok & l > 100", "negate l >= 0"),
            Step((70, 60, -1, 0, "SEVERE"), ValueError, "p, u ok & l < 0", "negate u <= 100"),
            Step((70, 160, 0, 0, "SEVERE"), ValueError, "p ok & u > 100", "negate u >= 0"),
            Step((70, -1, 0, 0, "SEVERE"), ValueError, "p ok & u < 0", "negate p <= 100"),
            Step((170, 0, 0, 0, "SEVERE"), ValueError, "p > 100", "negate p >= 0"),
            Step((-1, 0, 0, 0, "SEVERE"), ValueError, "p < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_credit_history_score, steps), 17)


if __name__ == "__main__":
    unittest.main()
