"""White-box testing - Loop Testing.
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Technique (Lab 9, simple loops). The only loop in this module is in US-18
calculate_credit_history_score:

    for value in (payment_score, utilisation_score, length_score):
        if value < 0 or value > 100: raise ValueError

It always walks over exactly 3 factors, so it cannot be skipped (0 passes)
or run 4 times (n + 1): those cases are infeasible. What can vary is the
pass in which the loop is left: an invalid factor ends it in pass 1, 2 or 3,
and valid factors make it complete all 3 passes. test_support.loops counts
the passes the loop really made.
Tool: unittest + coverage.py --branch.
"""

import unittest

from credit_scoring.credit_history import CreditHistoryScorer
calculate_credit_history_score = CreditHistoryScorer.calculate_credit_history_score
from test_support.loops import loop_cases


@loop_cases(calculate_credit_history_score, [
    # all three passes complete (n = 3): 0.45*80 + 0.30*70 + 0.25*60 = 72.0
    ("all_3_passes_clean", (80, 70, 60, 0, "CLEAN"), 3, 72.0),
    # all passes with the lowest and highest factor values
    ("all_3_passes_bounds", (0, 100, 0, 0, "CLEAN"), 3, 30.0),
    ("all_3_passes_then_recent", (80, 70, 60, 10, "RECENT"), 3, 45.0),
    ("exit_in_pass_1", (-1, 70, 60, 0, "CLEAN"), 1, ValueError),
    ("exit_in_pass_2", (80, 101, 60, 0, "CLEAN"), 2, ValueError),
    ("exit_in_pass_3", (80, 70, -5, 0, "CLEAN"), 3, ValueError),
    ("all_invalid_exit_in_pass_1", (101, -1, 200, 0, "CLEAN"), 1, ValueError),
    # after all 3 passes the code below the loop takes each of its paths
    ("all_3_passes_then_historic", (80, 70, 60, 0, "HISTORIC"), 3, 62.0),
    ("all_3_passes_then_severe_capped", (80, 70, 60, 0, "SEVERE"), 3, 20),
    ("all_3_passes_then_severe_below_cap", (10, 10, 10, 0, "SEVERE"), 3, 10.0),
    ("all_3_passes_then_floored", (0, 0, 0, 0, "RECENT"), 3, 0),
    ("all_3_passes_then_negative_penalty", (80, 70, 60, -1, "CLEAN"), 3, ValueError),
    ("all_3_passes_then_unknown_category", (80, 70, 60, 0, "UNKNOWN"), 3, ValueError),
])
class TestCreditHistoryScoreLoop(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
