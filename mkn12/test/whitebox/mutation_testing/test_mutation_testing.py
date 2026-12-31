"""White-box testing - Mutation Testing.
Owner: Meet Nayak (mkn12) - module credit_scoring/applicant.py, class ApplicantManager

Technique (Lecture 10 / Lab 10). tools/mutation_analysis.py made 175 mutants
of this module (AOR, ROR, COR, UOI and constant replacement) and ran our
other test packages against them: 173 were killed. The 2 live mutants both
change the JSON indentation in save_applicants (indent=2 -> 3 or 1). They
are equivalent mutants: only the white space of the file changes, the data
read back is the same. The test below shows that, so the two mutants are
listed in tools/equivalent_mutants/mkn12.json instead of needing a new test.
test_mutation_score.py re-runs the analysis and fails if a mutant that is
not known to be equivalent survives. The Pynguin-generated mutation tests
are in test_pynguin_mutation.py.
Tool: unittest + tools/mutation_analysis.py (+ Pynguin MUTATION_ANALYSIS).
"""

import json
import unittest

from credit_scoring.applicant import ApplicantManager
load_applicants = ApplicantManager.load_applicants
save_applicants = ApplicantManager.save_applicants
from mkn12.test.fixtures import registry_with_one, temp_path


class TestIndentMutantsAreEquivalent(unittest.TestCase):

    def test_indentation_does_not_change_the_data(self):
        """Files written with indent 1, 2 or 3 load back to the same registry."""
        registry = registry_with_one()
        loaded = []
        for indent in (1, 2, 3):
            path = temp_path("applicants.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(list(registry.values()), handle, indent=indent)
            loaded.append(load_applicants(path))
        self.assertEqual(loaded, [registry] * 3)

    def test_save_then_load_round_trip(self):
        path = temp_path("applicants.json")
        self.assertEqual(save_applicants(registry_with_one(), path), 1)
        self.assertEqual(load_applicants(path), registry_with_one())


if __name__ == "__main__":
    unittest.main()
