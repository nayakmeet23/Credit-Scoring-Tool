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


# US-30 determine_interest_rate - 18 frames from tsl/US-30_determine_interest_rate.tsl
@tsl_frames(determine_interest_rate, os.path.join(TSL, "US-30_determine_interest_rate.tsl"), [
    (1, ('BEST', 10000, 36), ValueError),
    (2, ('GOOD', 10000, 36), 8.9),
    (3, ('FAIR', 10000, 36), 13.9),
    (4, ('VERY_POOR', 10000, 36), None),
    (5, ('GOOD', 999, 36), ValueError),
    (6, ('GOOD', 10000, 85), ValueError),
    (7, ('EXCELLENT', 2000, 36), 7.9),
    (8, ('EXCELLENT', 2000, 72), 8.9),
    (9, ('EXCELLENT', 10000, 36), 5.9),
    (10, ('EXCELLENT', 10000, 72), 6.9),
    (11, ('EXCELLENT', 30000, 36), 5.4),
    (12, ('EXCELLENT', 30000, 72), 6.4),
    (13, ('POOR', 2000, 36), 23.9),
    (14, ('POOR', 2000, 72), 24.9),
    (15, ('POOR', 10000, 36), 21.9),
    (16, ('POOR', 10000, 72), 22.9),
    (17, ('POOR', 30000, 36), 21.4),
    (18, ('POOR', 30000, 72), 22.4),
])
class TestDetermineInterestRateFrames(unittest.TestCase):
    pass


# US-31 make_lending_decision - 17 frames from tsl/US-31_make_lending_decision.tsl
@tsl_frames(make_lending_decision, os.path.join(TSL, "US-31_make_lending_decision.tsl"), [
    (1, (-1, 'AFFORDABLE', 'CLEAR', 'CLEAN'), ValueError),
    (2, (800, 'UNAFFORDABLE', 'CLEAR', 'CLEAN'), 'DECLINE'),
    (3, (800, 'AFFORDABLE', 'HIGH_RISK', 'CLEAN'), 'REFER'),
    (4, (800, 'AFFORDABLE', 'BLOCK', 'CLEAN'), 'DECLINE'),
    (5, (800, 'AFFORDABLE', 'CLEAR', 'SEVERE'), 'DECLINE'),
    (6, (500, 'AFFORDABLE', 'CLEAR', 'CLEAN'), 'DECLINE'),
    (7, (500, 'AFFORDABLE', 'CLEAR', 'RECENT'), 'DECLINE'),
    (8, (500, 'STRETCHED', 'CLEAR', 'CLEAN'), 'DECLINE'),
    (9, (500, 'STRETCHED', 'CLEAR', 'RECENT'), 'DECLINE'),
    (10, (650, 'AFFORDABLE', 'CLEAR', 'CLEAN'), 'REFER'),
    (11, (650, 'AFFORDABLE', 'CLEAR', 'RECENT'), 'REFER'),
    (12, (650, 'STRETCHED', 'CLEAR', 'CLEAN'), 'REFER'),
    (13, (650, 'STRETCHED', 'CLEAR', 'RECENT'), 'REFER'),
    (14, (800, 'AFFORDABLE', 'CLEAR', 'CLEAN'), 'APPROVE'),
    (15, (800, 'AFFORDABLE', 'CLEAR', 'RECENT'), 'APPROVE'),
    (16, (800, 'STRETCHED', 'CLEAR', 'CLEAN'), 'REFER'),
    (17, (800, 'STRETCHED', 'CLEAR', 'RECENT'), 'REFER'),
])
class TestMakeLendingDecisionFrames(unittest.TestCase):
    pass


# US-32 calculate_max_loan_amount - 18 frames from tsl/US-32_calculate_max_loan_amount.tsl
@tsl_frames(calculate_max_loan_amount, os.path.join(TSL, "US-32_calculate_max_loan_amount.tsl"), [
    (1, ('BEST', 40000, 0), ValueError),
    (2, ('GOOD', 40000, 0), 18000),
    (3, ('FAIR', 40000, 0), 12000),
    (4, ('VERY_POOR', 40000, 0), 0),
    (5, ('GOOD', -1, 0), ValueError),
    (6, ('GOOD', 40000, -1), ValueError),
    (7, ('EXCELLENT', 5000, 0), 3000),
    (8, ('EXCELLENT', 5000, 3000), 0),
    (9, ('EXCELLENT', 40000, 0), 24000),
    (10, ('EXCELLENT', 40000, 3000), 21000),
    (11, ('EXCELLENT', 200000, 0), 50000),
    (12, ('EXCELLENT', 200000, 3000), 50000),
    (13, ('POOR', 5000, 0), 0),
    (14, ('POOR', 5000, 3000), 0),
    (15, ('POOR', 40000, 0), 6000),
    (16, ('POOR', 40000, 3000), 3000),
    (17, ('POOR', 200000, 0), 30000),
    (18, ('POOR', 200000, 3000), 27000),
])
class TestCalculateMaxLoanAmountFrames(unittest.TestCase):
    pass


# US-33 apply_manual_override - 15 frames from tsl/US-33_apply_manual_override.tsl
@tsl_frames(apply_manual_override, os.path.join(TSL, "US-33_apply_manual_override.tsl"), [
    (1, ('MAYBE', 'APPROVE', 2, 'Customer provided extra documents'), ValueError),
    (2, ('APPROVE', 'APPROVE', 2, 'Customer provided extra documents'), 'APPROVE'),
    (3, ('REFER', 'MAYBE', 2, 'Customer provided extra documents'), ValueError),
    (4, ('REFER', 'DECLINE', 2, 'Customer provided extra documents'), 'DECLINE'),
    (5, ('REFER', 'APPROVE', 4, 'Customer provided extra documents'), ValueError),
    (6, ('REFER', 'APPROVE', 1, 'Customer provided extra documents'), PermissionError),
    (7, ('REFER', 'APPROVE', 2, 'too short'), ValueError),
    (8, ('REFER', 'APPROVE', 2, 'Customer provided extra documents'), 'APPROVE'),
    (9, ('REFER', 'APPROVE', 3, 'Customer provided extra documents'), 'APPROVE'),
    (10, ('REFER', 'REFER', 2, 'Customer provided extra documents'), 'REFER'),
    (11, ('REFER', 'REFER', 3, 'Customer provided extra documents'), 'REFER'),
    (12, ('DECLINE', 'APPROVE', 2, 'Customer provided extra documents'), PermissionError),
    (13, ('DECLINE', 'APPROVE', 3, 'Customer provided extra documents'), 'APPROVE'),
    (14, ('DECLINE', 'REFER', 2, 'Customer provided extra documents'), 'REFER'),
    (15, ('DECLINE', 'REFER', 3, 'Customer provided extra documents'), 'REFER'),
])
class TestApplyManualOverrideFrames(unittest.TestCase):
    pass


# US-34 generate_decline_reasons - 10 frames from tsl/US-34_generate_decline_reasons.tsl
@tsl_frames(generate_decline_reasons, os.path.join(TSL, "US-34_generate_decline_reasons.tsl"), [
    (1, (600, 0.3, 'HISTORIC'), ['POLICY_RULES']),
    (2, (600, 0.3, 'SEVERE'), ['ADVERSE_CREDIT_HISTORY']),
    (3, (500, 0.3, 'CLEAN'), ['LOW_CREDIT_SCORE']),
    (4, (500, 0.3, 'RECENT'), ['LOW_CREDIT_SCORE', 'ADVERSE_CREDIT_HISTORY']),
    (5, (500, 0.5, 'CLEAN'), ['LOW_CREDIT_SCORE', 'HIGH_DEBT_TO_INCOME']),
    (6, (500, 0.5, 'RECENT'), ['LOW_CREDIT_SCORE', 'HIGH_DEBT_TO_INCOME', 'ADVERSE_CREDIT_HISTORY']),
    (7, (600, 0.3, 'CLEAN'), ['POLICY_RULES']),
    (8, (600, 0.3, 'RECENT'), ['ADVERSE_CREDIT_HISTORY']),
    (9, (600, 0.5, 'CLEAN'), ['HIGH_DEBT_TO_INCOME']),
    (10, (600, 0.5, 'RECENT'), ['HIGH_DEBT_TO_INCOME', 'ADVERSE_CREDIT_HISTORY']),
])
class TestGenerateDeclineReasonsFrames(unittest.TestCase):
    pass


# US-35 format_credit_report - 8 frames from tsl/US-35_format_credit_report.tsl
@tsl_frames(format_credit_report, os.path.join(TSL, "US-35_format_credit_report.tsl"), [
    (1, ('', 640, 'FAIR', 'REFER', 8.9), ValueError),
    (2, ('Meet Nayak', 640, 'FAIR', 'MAYBE', 8.9), ValueError),
    (3, ('Meet Nayak', 760, 'GOOD', 'APPROVE', 8.9), ('CREDIT ASSESSMENT REPORT\n'
      'Applicant: Meet Nayak\n'
      'Score: 760 / 999 (GOOD)\n'
      'Decision: APPROVED at 8.9% APR')),
    (4, ('Meet Nayak', 760, 'GOOD', 'APPROVE', None), ValueError),
    (5, ('Meet Nayak', 640, 'FAIR', 'REFER', 8.9), ('CREDIT ASSESSMENT REPORT\n'
      'Applicant: Meet Nayak\n'
      'Score: 640 / 999 (FAIR)\n'
      'Decision: REFERRED for manual underwriting')),
    (6, ('Meet Nayak', 640, 'FAIR', 'REFER', None), ('CREDIT ASSESSMENT REPORT\n'
      'Applicant: Meet Nayak\n'
      'Score: 640 / 999 (FAIR)\n'
      'Decision: REFERRED for manual underwriting')),
    (7, ('Meet Nayak', 300, 'VERY_POOR', 'DECLINE', 8.9), ('CREDIT ASSESSMENT REPORT\n'
      'Applicant: Meet Nayak\n'
      'Score: 300 / 999 (VERY_POOR)\n'
      'Decision: DECLINED')),
    (8, ('Meet Nayak', 300, 'VERY_POOR', 'DECLINE', None), ('CREDIT ASSESSMENT REPORT\n'
      'Applicant: Meet Nayak\n'
      'Score: 300 / 999 (VERY_POOR)\n'
      'Decision: DECLINED')),
])
class TestFormatCreditReportFrames(unittest.TestCase):
    pass


# US-36 calculate_portfolio_statistics - 6 frames from tsl/US-36_calculate_portfolio_statistics.tsl
@tsl_frames(calculate_portfolio_statistics, os.path.join(TSL, "US-36_calculate_portfolio_statistics.tsl"), [
    (1, ([],), ValueError),
    (2, ([result(720, 'APPROVE')],), {'approval_rate': 1.0,
      'average_score': 720.0,
      'count': 1,
      'highest_score': 720,
      'lowest_score': 720}),
    (3, ([result(720, 'DECLINE')],), {'approval_rate': 0.0,
      'average_score': 720.0,
      'count': 1,
      'highest_score': 720,
      'lowest_score': 720}),
    (4, ([result(600, 'APPROVE'), result(450, 'APPROVE'), result(900, 'APPROVE')],), {'approval_rate': 1.0,
      'average_score': 650.0,
      'count': 3,
      'highest_score': 900,
      'lowest_score': 450}),
    (5, ([result(600, 'APPROVE'), result(450, 'DECLINE'), result(900, 'REFER')],), {'approval_rate': 0.333,
      'average_score': 650.0,
      'count': 3,
      'highest_score': 900,
      'lowest_score': 450}),
    (6, ([result(600, 'DECLINE'), result(450, 'REFER'), result(900, 'DECLINE')],), {'approval_rate': 0.0,
      'average_score': 650.0,
      'count': 3,
      'highest_score': 900,
      'lowest_score': 450}),
])
class TestCalculatePortfolioStatisticsFrames(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
