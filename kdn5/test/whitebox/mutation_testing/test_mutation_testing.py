"""White-box testing - Mutation Testing (tests that kill live mutants).
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

Technique (Lecture 10 / Lab 10). tools/mutation_analysis.py made 364 mutants
of this module (AOR, ROR, COR, UOI and constant replacement) and ran our
other test packages against them. 12 mutants stayed live. Each one was
checked by hand:
  * 6 are equivalent mutants (they cannot change any result) and are listed
    with the reason in tools/equivalent_mutants/kdn5.json;
  * 6 showed a missing test. The tests below kill them; the mutant each test
    targets is named in the test.
test_mutation_score.py re-runs the analysis and fails if a mutant that is
not known to be equivalent survives. The Pynguin-generated mutation tests
are in test_pynguin_mutation.py.
Tool: unittest + tools/mutation_analysis.py (+ Pynguin MUTATION_ANALYSIS).
"""

import unittest

from credit_scoring.credit_history import CreditHistoryScorer
calculate_credit_history_score = CreditHistoryScorer.calculate_credit_history_score
calculate_credit_utilisation = CreditHistoryScorer.calculate_credit_utilisation
calculate_payment_history_score = CreditHistoryScorer.calculate_payment_history_score
score_credit_history_length = CreditHistoryScorer.score_credit_history_length


class TestKillPaymentHistoryMutants(unittest.TestCase):

    def test_kills_floor_constant_0_to_1(self):
        """Mutant `if score < 1: score = 0` - a score between 0 and 1 must be kept."""
        # 17/26 = 65.38% on time, minus 35 (7 late) and 30 (2 missed) = 0.38 -> 0.4
        self.assertEqual(calculate_payment_history_score(17, 7, 2), 0.4)


class TestKillUtilisationMutants(unittest.TestCase):

    def test_kills_round_4_to_5(self):
        """Mutant `round(..., 5)` - the ratio is rounded to 4 decimal places."""
        self.assertEqual(calculate_credit_utilisation(1, 3), 0.3333)


class TestKillHistoryLengthMutants(unittest.TestCase):

    def test_kills_negative_check_0_to_minus_1(self):
        """Mutant `oldest_account_months < -1` - a negative oldest age (-0.5) is rejected as negative.

        The mutant still raises ValueError (from the "average older than oldest"
        check), so only the error message tells the two apart - the officer
        must be told the real problem.
        """
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            score_credit_history_length(-0.5, 0)

    def test_negative_fraction_of_average_rejected(self):
        """Same check for the average account age (the matching mutant was already killed)."""
        with self.assertRaises(ValueError):
            score_credit_history_length(24, -0.5)


class TestKillCreditHistoryScoreMutants(unittest.TestCase):

    def test_kills_floor_constant_0_to_1(self):
        """Mutant `if score < 1: score = 0` - 0.30 * 85 = 25.5, RECENT -25 -> 0.5 is kept."""
        self.assertEqual(calculate_credit_history_score(0, 85, 0, 0, "RECENT"), 0.5)

    def test_kills_round_1_to_2(self):
        """Mutant `round(score, 2)` - 0.45 * 1 = 0.45 is reported with one decimal (0.5)."""
        self.assertEqual(calculate_credit_history_score(1, 0, 0, 0, "CLEAN"), 0.5)

    def test_kills_severe_cap_20_to_19(self):
        """Mutant `if score > 19: score = 20` - a SEVERE score of 19.5 stays 19.5 (cap is 20)."""
        self.assertEqual(calculate_credit_history_score(0, 65, 0, 0, "SEVERE"), 19.5)


if __name__ == "__main__":
    unittest.main()
