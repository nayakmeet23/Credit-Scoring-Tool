"""White-box testing - Condition Testing (truth tables).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique (Lab 9): every decision (if / elif / while) is split into its
simple conditions c1, c2, ... and the truth table of all 2^n combinations is
built. Each feasible combination is one test case; impossible combinations
are listed as infeasible with the reason. Each test runs the function under
test_support.truth_table, which evaluates every simple condition at the
decision line (ignoring short-circuiting) and checks that the claimed
combination really happened before checking the result.
Tool: unittest + coverage.py --branch.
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
from test_support.truth_table import truth_table


# US-28 calculate_overall_score - 2 decision(s)
#   D1: value < 0 or value > 100   [c1 = value < 0, c2 = value > 100]
#   D2: credit_history_score < 20 and weighted > 40   [c1 = credit_history_score < 20, c2 = weighted > 40]
@truth_table(calculate_overall_score, "D1", [
    ("TF", (-1, 0, 0), ValueError),
    ("FT", (101, 0, 0), ValueError),
    ("FF", (0, 0, 0), 0),
], infeasible={
    "TT": "the two conditions contradict: value < 0 and value > 100 cannot both be true",
})
@truth_table(calculate_overall_score, "D2", [
    ("TT", (7, 83, 86), 400),
    ("TF", (0, 0, 0), 0),
    ("FT", (81, 7, 6), 438),
    ("FF", (43, 5, 8), 246),
])
class TestCalculateOverallScoreConditions(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
