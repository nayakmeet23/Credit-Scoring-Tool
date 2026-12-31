"""White-box testing - Loop Testing.
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique (Lab 9, simple loops). Two loops:
  US-36 calculate_portfolio_statistics: for result in results - no maximum,
        so 0, 1, 2, typical (5) and large (100) passes. An empty list is
        rejected before the loop (0 passes, ValueError).
  US-28 calculate_overall_score: for value in (three factor scores) - a fixed
        loop of 3, so 0 and 4 passes are infeasible; it is left in pass 1, 2
        or 3 by an invalid factor, or completes all 3 passes.
test_support.loops counts the passes the loop really made.
Tool: unittest + coverage.py --branch.
"""

import unittest

from credit_scoring.decision import LendingDecisionEngine
calculate_overall_score = LendingDecisionEngine.calculate_overall_score
calculate_portfolio_statistics = LendingDecisionEngine.calculate_portfolio_statistics
from test_support.loops import loop_cases


def result(score, decision):
    return {"score": score, "decision": decision}


FIVE = [result(600, "APPROVE"), result(450, "DECLINE"), result(900, "APPROVE"),
        result(720, "REFER"), result(330, "DECLINE")]
HUNDRED = [result(10 * n, "APPROVE" if n % 2 == 0 else "DECLINE") for n in range(100)]


@loop_cases(calculate_portfolio_statistics, [
    ("skip_loop_empty_list", ([],), 0, ValueError),
    ("one_pass", ([result(700, "APPROVE")],), 1,
     {"count": 1, "average_score": 700.0, "lowest_score": 700, "highest_score": 700,
      "approval_rate": 1.0}),
    ("two_passes", ([result(500, "DECLINE"), result(800, "APPROVE")],), 2,
     {"count": 2, "average_score": 650.0, "lowest_score": 500, "highest_score": 800,
      "approval_rate": 0.5}),
    ("typical_5_passes", (FIVE,), 5,
     {"count": 5, "average_score": 600.0, "lowest_score": 330, "highest_score": 900,
      "approval_rate": 0.4}),
    ("large_100_passes", (HUNDRED,), 100,
     {"count": 100, "average_score": 495.0, "lowest_score": 0, "highest_score": 990,
      "approval_rate": 0.5}),
])
class TestPortfolioStatisticsLoop(unittest.TestCase):
    pass


@loop_cases(calculate_overall_score, [
    # 0.5*80 + 0.3*60 + 0.2*50 = 68 -> round(68 * 9.99) = 679
    ("all_3_passes", (80, 60, 50), 3, 679),
    ("all_3_passes_bounds", (100, 0, 100), 3, 699),     # 70 * 9.99 = 699.3
    # 0.5*10 + 0.3*100 + 0.2*100 = 55, capped at 40 for a history under 20 -> 400
    ("all_3_passes_then_capped", (10, 100, 100), 3, 400),
    ("exit_in_pass_1", (-1, 60, 50), 1, ValueError),
    ("exit_in_pass_2", (80, 101, 50), 2, ValueError),
    ("exit_in_pass_3", (80, 60, -1), 3, ValueError),
])
class TestOverallScoreLoop(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
