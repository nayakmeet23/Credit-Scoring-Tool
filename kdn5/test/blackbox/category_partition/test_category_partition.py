"""Black-box testing - Category Partition (TSLgenerator).
Owner: Kashish Nihlani (kdn5) - module credit_scoring/credit_history.py, class CreditHistoryScorer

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

from credit_scoring.credit_history import CreditHistoryScorer
assess_default_record = CreditHistoryScorer.assess_default_record
calculate_account_mix_score = CreditHistoryScorer.calculate_account_mix_score
calculate_credit_history_score = CreditHistoryScorer.calculate_credit_history_score
calculate_credit_utilisation = CreditHistoryScorer.calculate_credit_utilisation
calculate_enquiry_penalty = CreditHistoryScorer.calculate_enquiry_penalty
calculate_payment_history_score = CreditHistoryScorer.calculate_payment_history_score
check_bankruptcy_status = CreditHistoryScorer.check_bankruptcy_status
score_credit_history_length = CreditHistoryScorer.score_credit_history_length
score_credit_utilisation = CreditHistoryScorer.score_credit_utilisation
from test_support.tsl import tsl_frames

TSL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tsl")


# US-10 calculate_payment_history_score - 11 frames from tsl/US-10_calculate_payment_history_score.tsl
@tsl_frames(calculate_payment_history_score, os.path.join(TSL, "US-10_calculate_payment_history_score.tsl"), [
    (1, (-1, 0, 0), ValueError),
    (2, (18, -1, 0), ValueError),
    (3, (18, 0, -1), ValueError),
    (4, (0, 0, 0), 50),
    (5, (0, 0, 1), 0),
    (6, (0, 2, 0), 0),
    (7, (0, 2, 1), 0),
    (8, (18, 0, 0), 100.0),
    (9, (18, 0, 1), 79.7),
    (10, (18, 2, 0), 80.0),
    (11, (18, 2, 1), 60.7),
])
class TestCalculatePaymentHistoryScoreFrames(unittest.TestCase):
    pass


# US-11 calculate_credit_utilisation - 7 frames from tsl/US-11_calculate_credit_utilisation.tsl
@tsl_frames(calculate_credit_utilisation, os.path.join(TSL, "US-11_calculate_credit_utilisation.tsl"), [
    (1, (-1, 3000), ValueError),
    (2, (750, -1), ValueError),
    (3, (0, 0), 0.0),
    (4, (0, 3000), 0.0),
    (5, (750, 0), ValueError),
    (6, (750, 3000), 0.25),
    (7, (4500, 3000), 1.5),
])
class TestCalculateCreditUtilisationFrames(unittest.TestCase):
    pass


# US-12 score_credit_utilisation - 13 frames from tsl/US-12_score_credit_utilisation.tsl
@tsl_frames(score_credit_utilisation, os.path.join(TSL, "US-12_score_credit_utilisation.tsl"), [
    (1, (-0.01,), ValueError),
    (2, (0.0,), 100),
    (3, (0.1,), 100),
    (4, (0.11,), 80),
    (5, (0.3,), 80),
    (6, (0.31,), 60),
    (7, (0.5,), 60),
    (8, (0.51,), 30),
    (9, (0.75,), 30),
    (10, (0.76,), 10),
    (11, (1.0,), 10),
    (12, (1.01,), 0),
    (13, (5.0,), 0),
])
class TestScoreCreditUtilisationFrames(unittest.TestCase):
    pass


# US-13 score_credit_history_length - 12 frames from tsl/US-13_score_credit_history_length.tsl
@tsl_frames(score_credit_history_length, os.path.join(TSL, "US-13_score_credit_history_length.tsl"), [
    (1, (-1, 0), ValueError),
    (2, (36, -1), ValueError),
    (3, (36, 37), ValueError),
    (4, (3, 3), 0),
    (5, (12, 6), 10),
    (6, (12, 12), 25),
    (7, (36, 6), 35),
    (8, (36, 12), 50),
    (9, (90, 6), 60),
    (10, (90, 12), 75),
    (11, (150, 6), 85),
    (12, (150, 12), 100),
])
class TestScoreCreditHistoryLengthFrames(unittest.TestCase):
    pass


# US-14 calculate_enquiry_penalty - 8 frames from tsl/US-14_calculate_enquiry_penalty.tsl
@tsl_frames(calculate_enquiry_penalty, os.path.join(TSL, "US-14_calculate_enquiry_penalty.tsl"), [
    (1, (-1, 1), ValueError),
    (2, (3, -1), ValueError),
    (3, (0, 1), 0),
    (4, (0, 4), 0),
    (5, (3, 1), 30),
    (6, (3, 4), 15),
    (7, (8, 1), 50),
    (8, (8, 4), 25),
])
class TestCalculateEnquiryPenaltyFrames(unittest.TestCase):
    pass


# US-15 assess_default_record - 15 frames from tsl/US-15_assess_default_record.tsl
@tsl_frames(assess_default_record, os.path.join(TSL, "US-15_assess_default_record.tsl"), [
    (1, (-1, 24, False), ValueError),
    (2, (4, 24, False), 'RECENT'),
    (3, (1, -1, False), ValueError),
    (4, (0, 6, True), 'SEVERE'),
    (5, (0, 6, False), 'CLEAN'),
    (6, (0, 24, True), 'SEVERE'),
    (7, (0, 24, False), 'CLEAN'),
    (8, (0, 100, True), 'HISTORIC'),
    (9, (0, 100, False), 'CLEAN'),
    (10, (1, 6, True), 'SEVERE'),
    (11, (1, 6, False), 'RECENT'),
    (12, (1, 24, True), 'SEVERE'),
    (13, (1, 24, False), 'HISTORIC'),
    (14, (1, 100, True), 'HISTORIC'),
    (15, (1, 100, False), 'HISTORIC'),
])
class TestAssessDefaultRecordFrames(unittest.TestCase):
    pass


# US-16 check_bankruptcy_status - 7 frames from tsl/US-16_check_bankruptcy_status.tsl
@tsl_frames(check_bankruptcy_status, os.path.join(TSL, "US-16_check_bankruptcy_status.tsl"), [
    (1, (True, True, -1), ValueError),
    (2, (True, True, 2), 'HIGH_RISK'),
    (3, (True, True, 8), 'CLEAR'),
    (4, (True, False, 0), 'BLOCK'),
    (5, (False, True, 2), ValueError),
    (6, (False, True, 8), ValueError),
    (7, (False, False, 0), 'CLEAR'),
])
class TestCheckBankruptcyStatusFrames(unittest.TestCase):
    pass


# US-17 calculate_account_mix_score - 11 frames from tsl/US-17_calculate_account_mix_score.tsl
@tsl_frames(calculate_account_mix_score, os.path.join(TSL, "US-17_calculate_account_mix_score.tsl"), [
    (1, (-1, 0, 0), ValueError),
    (2, (2, -1, 0), ValueError),
    (3, (2, 0, -1), ValueError),
    (4, (0, 0, 0), 0),
    (5, (0, 0, 1), 50),
    (6, (0, 1, 0), 50),
    (7, (0, 1, 1), 80),
    (8, (2, 0, 0), 50),
    (9, (2, 0, 1), 80),
    (10, (2, 1, 0), 80),
    (11, (2, 1, 1), 100),
])
class TestCalculateAccountMixScoreFrames(unittest.TestCase):
    pass


# US-18 calculate_credit_history_score - 14 frames from tsl/US-18_calculate_credit_history_score.tsl
@tsl_frames(calculate_credit_history_score, os.path.join(TSL, "US-18_calculate_credit_history_score.tsl"), [
    (1, (101, 70, 60, 0, 'CLEAN'), ValueError),
    (2, (80, -1, 60, 0, 'CLEAN'), ValueError),
    (3, (80, 70, 101, 0, 'CLEAN'), ValueError),
    (4, (80, 70, 60, -1, 'CLEAN'), ValueError),
    (5, (80, 70, 60, 20, 'CLEAN'), 68.0),
    (6, (80, 70, 60, 0, 'UNKNOWN'), ValueError),
    (7, (80, 70, 60, 0, 'CLEAN'), 72.0),
    (8, (80, 70, 60, 0, 'HISTORIC'), 62.0),
    (9, (80, 70, 60, 0, 'RECENT'), 47.0),
    (10, (80, 70, 60, 0, 'SEVERE'), 20),
    (11, (10, 10, 10, 0, 'CLEAN'), 10.0),
    (12, (10, 10, 10, 0, 'HISTORIC'), 0.0),
    (13, (10, 10, 10, 0, 'RECENT'), 0),
    (14, (10, 10, 10, 0, 'SEVERE'), 10.0),
])
class TestCalculateCreditHistoryScoreFrames(unittest.TestCase):
    pass


if __name__ == "__main__":
    unittest.main()
