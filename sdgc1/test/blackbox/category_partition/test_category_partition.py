"""Black-box testing - Category Partition (TSLgenerator).
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique (Lab 8, Ostrand & Balcer): for each function the parameters and
environment are split into categories, each category into choices, and
constraints are added ([error] and [single] give one frame, [property X] /
[if X] remove combinations that cannot happen). The specification for each
user story is in tsl/<story>_<function>.txt and the frames TSLgenerator
produced from it are in tsl/<story>_<function>.tsl:

    TSLgenerator-linux tsl/US-xx_<function>.txt -o tsl/US-xx_<function>.tsl

Every frame becomes exactly one test case below (frame number, concrete
inputs chosen for its choices, expected result). The last test of each class
checks that no frame was skipped.
Tool: TSLgenerator + Python unittest (run with coverage.py).
"""

import os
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
from test_support.tsl import tsl_frames

TSL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tsl")


def result(score, decision):
    return {"score": score, "decision": decision}


# US-28 calculate_overall_score - 11 frames from tsl/US-28_calculate_overall_score.tsl
@tsl_frames(calculate_overall_score, os.path.join(TSL, "US-28_calculate_overall_score.tsl"), [
    (1, (101, 100, 100), ValueError),
    (2, (70, -1, 100), ValueError),
    (3, (70, 100, 101), ValueError),
    (4, (10, 20, 20), 150),
    (5, (10, 20, 100), 310),
    (6, (10, 100, 20), 390),
    (7, (10, 100, 100), 400),
    (8, (70, 20, 20), 450),
    (9, (70, 20, 100), 609),
    (10, (70, 100, 20), 689),
    (11, (70, 100, 100), 849),
])
class TestCalculateOverallScoreFrames(unittest.TestCase):
    pass


# US-29 assign_risk_band - 11 frames from tsl/US-29_assign_risk_band.tsl
@tsl_frames(assign_risk_band, os.path.join(TSL, "US-29_assign_risk_band.tsl"), [
    (1, (1000,), ValueError),
    (2, (0,), 'VERY_POOR'),
    (3, (420,), 'VERY_POOR'),
    (4, (421,), 'POOR'),
    (5, (560,), 'POOR'),
    (6, (561,), 'FAIR'),
    (7, (720,), 'FAIR'),
    (8, (721,), 'GOOD'),
    (9, (880,), 'GOOD'),
    (10, (881,), 'EXCELLENT'),
    (11, (999,), 'EXCELLENT'),
])
class TestAssignRiskBandFrames(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
