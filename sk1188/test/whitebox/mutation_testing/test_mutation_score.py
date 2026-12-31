"""White-box testing - Mutation Testing: mutation score check.
Owner: Shivleela Kadamanchi (sk1188)

Runs tools/mutation_analysis.py for this member's module (every mutant
against every test of sk1188/test that calls the mutated method) and fails if
a live mutant is not one of the equivalent mutants recorded, with a reason,
in tools/equivalent_mutants/sk1188.json. In other words the mutation score,
killed / (total - equivalent), must be 100%.
Takes a few seconds. Tool: unittest + tools/mutation_analysis.py.
"""

import os
import signal
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import mutation_analysis  # noqa: E402


@unittest.skipUnless(hasattr(signal, "SIGALRM"), "mutation analysis needs SIGALRM (Linux/macOS)")
class TestMutationScore(unittest.TestCase):

    def test_no_unexplained_live_mutants(self):
        # Mutation testing runs the member's whole suite against every mutant,
        # so under coverage.py this package's figure is the coverage of that run.
        mutants, _ = mutation_analysis.analyse("sk1188", ["TestMutationScore"])
        equivalent = mutation_analysis.load_equivalent().get("sk1188", {})
        live = [m for m in mutants if m.status == "live"
                and (m.function, m.line, m.operator, m.description) not in equivalent]
        killed = sum(1 for m in mutants if m.status == "killed")
        score = killed / float(len(mutants) - (len(mutants) - killed - len(live)))
        print("\nsk1188: {} mutants, {} killed, mutation score {:.1%}".format(len(mutants), killed, score))
        self.assertEqual([], ["M{} {} line {} {} {}".format(m.number, m.function, m.line, m.operator,
                                                             m.description) for m in live])


if __name__ == "__main__":
    unittest.main()
