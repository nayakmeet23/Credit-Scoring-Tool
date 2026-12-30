"""White-box testing - Loop Testing.
Owner: Shivleela Kadamanchi (sk1188) - module credit_scoring/affordability.py, class AffordabilityCalculator

Technique (Lab 9, simple loop with a maximum). US-24
calculate_disposable_income adds the living cost of each dependant in a loop:

    for child in range(dependants):
        living_costs += 300 for the first two, 200 for each one after that

dependants is limited to 0-10, so n = 10 and the classic loop tests are
0, 1, 2, a typical m, n - 1, n and n + 1 passes. n + 1 (11 dependants) is
rejected before the loop, so it makes 0 passes and raises ValueError.
Pass 3 is the first one that takes the "200" branch inside the loop.
Base inputs: net 4000, housing 1000, debts 200 -> 2800 before living costs.
Tool: unittest + coverage.py --branch.
"""

import unittest

from credit_scoring.affordability import AffordabilityCalculator
calculate_disposable_income = AffordabilityCalculator.calculate_disposable_income
from test_support.loops import loop_cases


@loop_cases(calculate_disposable_income, [
    ("skip_loop_0_dependants", (4000, 1000, 200, 0), 0, 2050),        # 2800 - 750
    ("one_pass", (4000, 1000, 200, 1), 1, 1750),                      # 2800 - 1050
    ("two_passes", (4000, 1000, 200, 2), 2, 1450),                    # 2800 - 1350
    ("three_passes_first_cheaper_child", (4000, 1000, 200, 3), 3, 1250),  # 2800 - 1550
    ("typical_5_passes", (4000, 1000, 200, 5), 5, 850),               # 2800 - 1950
    ("n_minus_1_9_passes", (4000, 1000, 200, 9), 9, 50),              # 2800 - 2750
    ("n_10_passes", (4000, 1000, 200, 10), 10, -150),                 # 2800 - 2950
    ("n_plus_1_rejected", (4000, 1000, 200, 11), 0, ValueError),
    ("negative_rejected", (4000, 1000, 200, -1), 0, ValueError),
    ("negative_amount_rejected_before_loop", (-1, 1000, 200, 2), 0, ValueError),
])
class TestDisposableIncomeLoop(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
