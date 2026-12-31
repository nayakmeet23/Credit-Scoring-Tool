"""Research component - Concolic Testing (concrete + symbolic).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Each test is one concolic exploration: run a concrete input, record its
path (bytecode trace) and path condition, negate the last un-negated
predicate (depth-first), solve for the next input and repeat. Negations
with no solution are marked "UNSAT" (they match the infeasible leaves of
the symbolic trees). explore() fails if any step does not reach a new
path. Tool: unittest + test_support.concolic + coverage.py.
"""

import unittest

from credit_scoring.decision import LendingDecisionEngine
apply_manual_override = LendingDecisionEngine.apply_manual_override
assign_risk_band = LendingDecisionEngine.assign_risk_band
calculate_max_loan_amount = LendingDecisionEngine.calculate_max_loan_amount
calculate_overall_score = LendingDecisionEngine.calculate_overall_score
calculate_portfolio_statistics = LendingDecisionEngine.calculate_portfolio_statistics
determine_interest_rate = LendingDecisionEngine.determine_interest_rate
format_credit_report = LendingDecisionEngine.format_credit_report
generate_decline_reasons = LendingDecisionEngine.generate_decline_reasons
make_lending_decision = LendingDecisionEngine.make_lending_decision
from test_support.concolic import ConcolicStep as Step
from test_support.concolic import explore

REASON = "Customer provided extra documents"


class TestOverallScore(unittest.TestCase):
    """US-28: 9 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((65, 55, 45), 579, "all in range & h >= 20", "negate h >= 20"),
            Step((15, 55, 45), 330, "... & h < 20 & W <= 40", "negate W <= 40"),
            Step((15, 95, 95), 400, "... & h < 20 & W > 40", "negate s <= 100"),
            Step((15, 95, 105), ValueError, "h, a ok & s > 100", "negate s >= 0"),
            Step((15, 95, -5), ValueError, "h, a ok & s < 0", "negate a <= 100"),
            Step((15, 105, -5), ValueError, "h ok & a > 100", "negate a >= 0"),
            Step((15, -5, -5), ValueError, "h ok & a < 0", "negate h <= 100"),
            Step((105, -5, -5), ValueError, "h > 100", "negate h >= 0"),
            Step((-5, -5, -5), ValueError, "h < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_overall_score, steps), 9)


class TestRiskBand(unittest.TestCase):
    """US-29: 7 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((640,), "FAIR", "0 <= x <= 999 & x < 881 & x < 721 & x >= 561", "negate x >= 561"),
            Step((470,), "POOR", "... & x < 561 & x >= 421", "negate x >= 421"),
            Step((120,), "VERY_POOR", "... & x < 421", "negate x < 721"),
            Step((760,), "GOOD", "... & x >= 721", "negate x < 881"),
            Step((930,), "EXCELLENT", "... & x >= 881", "negate x <= 999"),
            Step((1930,), ValueError, "x >= 0 & x > 999", "negate x >= 0"),
            Step((-30,), ValueError, "x < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, assign_risk_band, steps), 7)


class TestInterestRate(unittest.TestCase):
    """US-30: 12 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step(("GOOD", 12000, 36), 8.9, "valid & m >= 5000 & m < 25000 & t <= 60", "negate t <= 60"),
            Step(("GOOD", 12000, 72), 9.9, "... & m < 25000 & t > 60", "negate m < 25000"),
            Step(("GOOD", 32000, 72), 9.4, "... & m >= 25000 & t > 60", "negate t > 60"),
            Step(("GOOD", 32000, 36), 8.4, "... & m >= 25000 & t <= 60", "negate m >= 5000"),
            Step(("GOOD", 3000, 36), 10.9, "... & m < 5000 & t <= 60", "negate t <= 60"),
            Step(("GOOD", 3000, 72), 11.9, "... & m < 5000 & t > 60", "negate t <= 84"),
            Step(("GOOD", 3000, 90), ValueError, "b, m ok & t >= 12 & t > 84", "negate t >= 12"),
            Step(("GOOD", 3000, 6), ValueError, "b, m ok & t < 12", "negate m <= 50000"),
            Step(("GOOD", 60000, 6), ValueError, "b ok & m >= 1000 & m > 50000", "negate m >= 1000"),
            Step(("GOOD", 600, 6), ValueError, "b ok & m < 1000", "negate b in BASE"),
            Step(("MEGA", 600, 6), ValueError, "b not VERY_POOR & b unknown", "negate b != VERY_POOR"),
            Step(("VERY_POOR", 600, 6), None, "b == VERY_POOR", "nothing left"),
        ]
        self.assertEqual(explore(self, determine_interest_rate, steps), 12)


class TestLendingDecision(unittest.TestCase):
    """US-31: 10 feasible paths (2 UNSAT branches)."""

    def test_concolic_exploration(self):
        steps = [
            Step((800, "AFFORDABLE", "CLEAR", "CLEAN"), "APPROVE",
                 "valid & !BLOCK & !SEVERE & !UNAFF & x>=721 & AFF & CLEAR", "negate CLEAR"),
            Step((800, "AFFORDABLE", "HIGH_RISK", "CLEAN"), "REFER",
                 "... & x>=721 & AFF & !CLEAR & x>=561 (x<561 UNSAT)", "negate AFF"),
            Step((800, "STRETCHED", "HIGH_RISK", "CLEAN"), "REFER",
                 "... & x>=721 & !AFF & x>=561 (x<561 UNSAT)", "negate x>=721"),
            Step((600, "STRETCHED", "HIGH_RISK", "CLEAN"), "REFER", "... & x<721 & x>=561",
                 "negate x>=561"),
            Step((400, "STRETCHED", "HIGH_RISK", "CLEAN"), "DECLINE", "... & x<721 & x<561",
                 "negate !UNAFF"),
            Step((400, "UNAFFORDABLE", "HIGH_RISK", "CLEAN"), "DECLINE", "... & UNAFF",
                 "negate !SEVERE"),
            Step((400, "UNAFFORDABLE", "HIGH_RISK", "SEVERE"), "DECLINE", "valid & !BLOCK & SEVERE",
                 "negate !BLOCK"),
            Step((400, "UNAFFORDABLE", "BLOCK", "SEVERE"), "DECLINE", "valid & BLOCK",
                 "negate x <= 999"),
            Step((1400, "UNAFFORDABLE", "BLOCK", "SEVERE"), ValueError, "x >= 0 & x > 999",
                 "negate x >= 0"),
            Step((-4, "UNAFFORDABLE", "BLOCK", "SEVERE"), ValueError, "x < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, make_lending_decision, steps), 10)


class TestMaxLoanAmount(unittest.TestCase):
    """US-32: 7 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step(("FAIR", 40000, 1000), 11000, "valid band & 1000 <= limit <= 50000",
                 "negate limit <= 50000"),
            Step(("FAIR", 400000, 1000), 50000, "... & limit > 50000", "negate limit >= 1000"),
            Step(("FAIR", 4000, 1000), 0, "... & limit < 1000", "negate b in M"),
            Step(("SILVER", 4000, 1000), ValueError, "amounts ok & b unknown",
                 "negate b != VERY_POOR"),
            Step(("VERY_POOR", 4000, 1000), 0, "amounts ok & VERY_POOR", "negate d >= 0"),
            Step(("VERY_POOR", 4000, -1), ValueError, "i >= 0 & d < 0", "negate i >= 0"),
            Step(("VERY_POOR", -1, -1), ValueError, "i < 0", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_max_loan_amount, steps), 7)


class TestManualOverride(unittest.TestCase):
    """US-33: 13 feasible paths (1 UNSAT branch)."""

    def test_concolic_exploration(self):
        steps = [
            Step(("REFER", "APPROVE", 2, REASON), "APPROVE", "valid & o != s & s != DECLINE & l >= 2",
                 "negate l >= 2"),
            Step(("REFER", "APPROVE", 1, REASON), PermissionError, "... & s != DECLINE & l < 2",
                 "negate s != DECLINE"),
            Step(("DECLINE", "REFER", 1, REASON), PermissionError,
                 "... & s == DECLINE & o != APPROVE & l < 2", "negate l < 2"),
            Step(("DECLINE", "REFER", 2, REASON), "REFER", "... & o != APPROVE & l >= 2",
                 "negate o != APPROVE"),
            Step(("DECLINE", "APPROVE", 2, REASON), PermissionError,
                 "... & s == DECLINE & o == APPROVE & l < 3", "negate l < 3"),
            Step(("DECLINE", "APPROVE", 3, REASON), "APPROVE",
                 "... & l >= 3 & l >= 2 (l < 2 UNSAT)", "negate o != s"),
            Step(("APPROVE", "APPROVE", 3, REASON), "APPROVE", "valid & o == s",
                 "negate len(r) >= 10"),
            Step(("APPROVE", "APPROVE", 3, "too short"), ValueError, "... & r & len(r.strip()) < 10",
                 "negate r non-empty"),
            Step(("APPROVE", "APPROVE", 3, ""), ValueError, "... & not r", "negate l <= 3"),
            Step(("APPROVE", "APPROVE", 7, ""), ValueError, "decisions ok & l >= 1 & l > 3",
                 "negate l >= 1"),
            Step(("APPROVE", "APPROVE", 0, ""), ValueError, "decisions ok & l < 1",
                 "negate o known"),
            Step(("APPROVE", "LATER", 0, ""), ValueError, "s known & o unknown", "negate s known"),
            Step(("SOON", "LATER", 0, ""), ValueError, "s unknown", "nothing left"),
        ]
        self.assertEqual(explore(self, apply_manual_override, steps), 13)


class TestDeclineReasons(unittest.TestCase):
    """US-34: 8 feasible paths."""

    def test_concolic_exploration(self):
        steps = [
            Step((650, 0.2, "CLEAN"), ["POLICY_RULES"], "!LOW & !HIGH & !ADV", "negate !ADV"),
            Step((650, 0.2, "SEVERE"), ["ADVERSE_CREDIT_HISTORY"], "!LOW & !HIGH & ADV",
                 "negate !HIGH"),
            Step((650, 0.6, "SEVERE"), ["HIGH_DEBT_TO_INCOME", "ADVERSE_CREDIT_HISTORY"],
                 "!LOW & HIGH & ADV", "negate ADV"),
            Step((650, 0.6, "CLEAN"), ["HIGH_DEBT_TO_INCOME"], "!LOW & HIGH & !ADV", "negate !LOW"),
            Step((350, 0.6, "CLEAN"), ["LOW_CREDIT_SCORE", "HIGH_DEBT_TO_INCOME"],
                 "LOW & HIGH & !ADV", "negate !ADV"),
            Step((350, 0.6, "RECENT"),
                 ["LOW_CREDIT_SCORE", "HIGH_DEBT_TO_INCOME", "ADVERSE_CREDIT_HISTORY"],
                 "LOW & HIGH & ADV", "negate HIGH"),
            Step((350, 0.2, "RECENT"), ["LOW_CREDIT_SCORE", "ADVERSE_CREDIT_HISTORY"],
                 "LOW & !HIGH & ADV", "negate ADV"),
            Step((350, 0.2, "CLEAN"), ["LOW_CREDIT_SCORE"], "LOW & !HIGH & !ADV", "nothing left"),
        ]
        self.assertEqual(explore(self, generate_decline_reasons, steps), 8)


class TestCreditReport(unittest.TestCase):
    """US-35: 6 feasible paths."""

    def test_concolic_exploration(self):
        header = "CREDIT ASSESSMENT REPORT\nApplicant: Aisha Khan\nScore: 516 / 999 (POOR)\n"
        steps = [
            Step(("Aisha Khan", 516, "POOR", "DECLINE", None), header + "Decision: DECLINED",
                 "n & d known & d != APPROVE & d != REFER", "negate d != REFER"),
            Step(("Aisha Khan", 516, "POOR", "REFER", None),
                 header + "Decision: REFERRED for manual underwriting", "... & d == REFER",
                 "negate d != APPROVE"),
            Step(("Aisha Khan", 516, "POOR", "APPROVE", None), ValueError,
                 "... & d == APPROVE & r is None", "negate r is None"),
            Step(("Aisha Khan", 516, "POOR", "APPROVE", 21.9),
                 header + "Decision: APPROVED at 21.9% APR", "... & d == APPROVE & r given",
                 "negate d known"),
            Step(("Aisha Khan", 516, "POOR", "ESCALATE", 21.9), ValueError, "n & d unknown",
                 "negate n"),
            Step(("", 516, "POOR", "ESCALATE", 21.9), ValueError, "not n", "nothing left"),
        ]
        self.assertEqual(explore(self, format_credit_report, steps), 6)


def _r(*pairs):
    return ([{"score": score, "decision": decision} for score, decision in pairs],)


def _s(scores, approved):
    return {"count": len(scores), "average_score": round(sum(scores) / len(scores), 1),
            "lowest_score": min(scores), "highest_score": max(scores),
            "approval_rate": round(approved / len(scores), 3)}


class TestPortfolioStatistics(unittest.TestCase):
    """US-36: 15 feasible paths with the loop bounded to 2 iterations (2 UNSAT branches)."""

    def test_concolic_exploration(self):
        steps = [
            Step(_r((600, "REFER")), _s([600], 0), "R & !A0 & len(R) < 2", "negate len(R) < 2"),
            Step(_r((600, "REFER"), (600, "DECLINE")), _s([600, 600], 0),
                 "R & !A0 & n=2 & !LT & !GT & !A1", "negate !A1"),
            Step(_r((600, "REFER"), (600, "APPROVE")), _s([600, 600], 1),
                 "... & !LT & !GT & A1", "negate !GT"),
            Step(_r((600, "REFER"), (800, "APPROVE")), _s([600, 800], 1), "... & !LT & GT & A1",
                 "negate A1"),
            Step(_r((600, "REFER"), (800, "DECLINE")), _s([600, 800], 0), "... & !LT & GT & !A1",
                 "negate !LT"),
            Step(_r((600, "REFER"), (400, "DECLINE")), _s([600, 400], 0),
                 "... & LT & !GT & !A1 (GT UNSAT)", "negate !A1"),
            Step(_r((600, "REFER"), (400, "APPROVE")), _s([600, 400], 1), "... & LT & !GT & A1",
                 "negate !A0"),
            Step(_r((600, "APPROVE"), (400, "APPROVE")), _s([600, 400], 2),
                 "R & A0 & n=2 & LT & !GT & A1 (GT UNSAT)", "negate A1"),
            Step(_r((600, "APPROVE"), (400, "REFER")), _s([600, 400], 1), "... & A0 & LT & !A1",
                 "negate LT"),
            Step(_r((600, "APPROVE"), (800, "REFER")), _s([600, 800], 1), "... & A0 & GT & !A1",
                 "negate !A1"),
            Step(_r((600, "APPROVE"), (800, "APPROVE")), _s([600, 800], 2), "... & A0 & GT & A1",
                 "negate GT"),
            Step(_r((600, "APPROVE"), (600, "APPROVE")), _s([600, 600], 2),
                 "... & A0 & !LT & !GT & A1", "negate A1"),
            Step(_r((600, "APPROVE"), (600, "REFER")), _s([600, 600], 1),
                 "... & A0 & !LT & !GT & !A1", "negate len(R) >= 2"),
            Step(_r((600, "APPROVE")), _s([600], 1), "R & A0 & len(R) < 2", "negate R non-empty"),
            Step(([],), ValueError, "not R", "nothing left"),
        ]
        self.assertEqual(explore(self, calculate_portfolio_statistics, steps), 15)


if __name__ == "__main__":
    unittest.main()
