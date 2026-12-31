"""White-box testing - Mutation Testing (tests that kill live mutants).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique (Lecture 10 / Lab 10). tools/mutation_analysis.py made 272 mutants
of this module (AOR, ROR, COR, UOI and constant replacement) and ran our
other test packages against them. 5 mutants stayed live. Each one was
checked by hand:
  * 3 are equivalent mutants (listed with the reason in
    tools/equivalent_mutants/sdgc1.json);
  * 2 showed a missing test, killed below.
test_mutation_score.py re-runs the analysis and fails if a mutant that is
not known to be equivalent survives. The Pynguin-generated mutation tests
are in test_pynguin_mutation.py.
Tool: unittest + tools/mutation_analysis.py (+ Pynguin MUTATION_ANALYSIS).
"""

import unittest

from credit_scoring.decision import LendingDecisionEngine
calculate_max_loan_amount = LendingDecisionEngine.calculate_max_loan_amount
calculate_portfolio_statistics = LendingDecisionEngine.calculate_portfolio_statistics


class TestKillMaxLoanMutants(unittest.TestCase):

    def test_kills_min_loan_lt_to_le(self):
        """Mutant `if limit <= MIN_LOAN: return 0` - a limit of exactly 1,000 is offered."""
        # EXCELLENT: 5,000 x 0.6 = 3,000 - 2,000 existing debt = 1,000
        self.assertEqual(calculate_max_loan_amount("EXCELLENT", 5000, 2000), 1000)


class TestKillPortfolioMutants(unittest.TestCase):

    def test_kills_average_round_1_to_2(self):
        """Mutant `round(total / count, 2)` - the average (5 / 3) is shown with one decimal."""
        results = [{"score": 1, "decision": "APPROVE"}, {"score": 2, "decision": "DECLINE"},
                   {"score": 2, "decision": "DECLINE"}]
        self.assertEqual(calculate_portfolio_statistics(results)["average_score"], 1.7)


if __name__ == "__main__":
    unittest.main()
