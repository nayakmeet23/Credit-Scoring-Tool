"""Black-box testing - Random-Based Testing.
Owner: Sai Deekshith Goud Chenagani (sdgc1) - module credit_scoring/decision.py, class LendingDecisionEngine

Technique: random inputs from the whole domain, checked by an ORACLE
(independent re-statement of the rules, or invariants such as "a higher
score never gives a worse band"). Fixed seed for repeatable runs.
Tool: Python unittest + the standard random module.
The tests Pynguin generated with its RANDOM algorithm (Lab 9) are in
test_pynguin_random.py in this package.
"""

import random
import unittest

from credit_scoring.decision import LendingDecisionEngine, BASE_RATES, DECISIONS
apply_manual_override = LendingDecisionEngine.apply_manual_override
assign_risk_band = LendingDecisionEngine.assign_risk_band
calculate_max_loan_amount = LendingDecisionEngine.calculate_max_loan_amount
calculate_overall_score = LendingDecisionEngine.calculate_overall_score
calculate_portfolio_statistics = LendingDecisionEngine.calculate_portfolio_statistics
determine_interest_rate = LendingDecisionEngine.determine_interest_rate
format_credit_report = LendingDecisionEngine.format_credit_report
generate_decline_reasons = LendingDecisionEngine.generate_decline_reasons
make_lending_decision = LendingDecisionEngine.make_lending_decision

SEED = 7095
RUNS = 500
BAND_ORDER = ["VERY_POOR", "POOR", "FAIR", "GOOD", "EXCELLENT"]


class TestOverallScore(unittest.TestCase):
    """US-28: oracle = range 0-999 and the poor-history cap."""

    def test_random_factors(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            factors = [rng.randint(-10, 110) for _ in range(3)]
            if any(f < 0 or f > 100 for f in factors):
                with self.assertRaises(ValueError):
                    calculate_overall_score(*factors)
                continue
            score = calculate_overall_score(*factors)
            self.assertTrue(0 <= score <= 999)
            if factors[0] < 20:
                self.assertLessEqual(score, 400)


class TestRiskBand(unittest.TestCase):
    """US-29: oracle = a higher score never gets a worse band."""

    def test_random_scores(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            score = rng.randint(-50, 1050)
            if not 0 <= score <= 999:
                with self.assertRaises(ValueError):
                    assign_risk_band(score)
                continue
            band = assign_risk_band(score)
            higher = assign_risk_band(min(999, score + rng.randint(0, 100)))
            self.assertGreaterEqual(BAND_ORDER.index(higher), BAND_ORDER.index(band))


class TestInterestRate(unittest.TestCase):
    """US-30: oracle = rate within base - 0.5 and base + 3.0; None only for VERY_POOR."""

    def test_random_loans(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            band = rng.choice(BAND_ORDER + ["UNKNOWN"])
            amount, term = rng.randint(0, 60000), rng.randint(0, 100)
            if band == "VERY_POOR":
                self.assertIsNone(determine_interest_rate(band, amount, term))
                continue
            if band == "UNKNOWN" or not 1000 <= amount <= 50000 or not 12 <= term <= 84:
                with self.assertRaises(ValueError):
                    determine_interest_rate(band, amount, term)
                continue
            rate = determine_interest_rate(band, amount, term)
            self.assertTrue(BASE_RATES[band] - 0.5 <= rate <= BASE_RATES[band] + 3.0)


class TestLendingDecision(unittest.TestCase):
    """US-31: oracle = independent rule table."""

    def test_random_applications(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            score = rng.randint(-20, 1020)
            affordability = rng.choice(["AFFORDABLE", "STRETCHED", "UNAFFORDABLE"])
            bankruptcy = rng.choice(["CLEAR", "HIGH_RISK", "BLOCK"])
            defaults = rng.choice(["CLEAN", "HISTORIC", "RECENT", "SEVERE"])
            if not 0 <= score <= 999:
                with self.assertRaises(ValueError):
                    make_lending_decision(score, affordability, bankruptcy, defaults)
                continue
            if (bankruptcy == "BLOCK" or defaults == "SEVERE" or affordability == "UNAFFORDABLE"
                    or score < 561):
                expected = "DECLINE"
            elif score >= 721 and affordability == "AFFORDABLE" and bankruptcy == "CLEAR":
                expected = "APPROVE"
            else:
                expected = "REFER"
            self.assertEqual(make_lending_decision(score, affordability, bankruptcy, defaults),
                             expected)


class TestMaxLoanAmount(unittest.TestCase):
    """US-32: oracle = 0 or 1,000-50,000, a multiple of 100, never above income x multiplier."""

    def test_random_incomes(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            band = rng.choice(BAND_ORDER)
            income, debt = rng.randint(-100, 150000), rng.randint(-100, 20000)
            if income < 0 or debt < 0:
                with self.assertRaises(ValueError):
                    calculate_max_loan_amount(band, income, debt)
                continue
            amount = calculate_max_loan_amount(band, income, debt)
            self.assertTrue(amount == 0 or 1000 <= amount <= 50000)
            self.assertEqual(amount % 100, 0)
            self.assertLessEqual(amount, income * 0.6)


class TestManualOverride(unittest.TestCase):
    """US-33: oracle = independent permission rules."""

    def test_random_overrides(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            system, override = rng.choice(DECISIONS), rng.choice(DECISIONS + ("OTHER",))
            level = rng.randint(0, 4)
            reason = rng.choice(["", "too short", "Checked payslips and bank statements"])
            if override == "OTHER" or not 1 <= level <= 3 or len(reason.strip()) < 10:
                with self.assertRaises(ValueError):
                    apply_manual_override(system, override, level, reason)
            elif override == system:
                self.assertEqual(apply_manual_override(system, override, level, reason), system)
            elif (system == "DECLINE" and override == "APPROVE" and level < 3) or level < 2:
                with self.assertRaises(PermissionError):
                    apply_manual_override(system, override, level, reason)
            else:
                self.assertEqual(apply_manual_override(system, override, level, reason), override)


class TestDeclineReasons(unittest.TestCase):
    """US-34: oracle = reasons are exactly the rules that fire (or POLICY_RULES)."""

    def test_random_declines(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            score, dti = rng.randint(0, 999), round(rng.uniform(0, 1), 3)
            category = rng.choice(["CLEAN", "HISTORIC", "RECENT", "SEVERE"])
            expected = [code for code, fired in [
                ("LOW_CREDIT_SCORE", score < 561), ("HIGH_DEBT_TO_INCOME", dti >= 0.45),
                ("ADVERSE_CREDIT_HISTORY", category in ("RECENT", "SEVERE"))] if fired]
            self.assertEqual(generate_decline_reasons(score, dti, category),
                             expected or ["POLICY_RULES"])


class TestCreditReport(unittest.TestCase):
    """US-35: oracle = report has 4 lines, the name and score appear in it."""

    def test_random_reports(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            name = rng.choice(["", "Priya Sharma", "Tom Li", "A"])
            decision = rng.choice(DECISIONS + ("UNKNOWN",))
            rate = rng.choice([None, round(rng.uniform(0, 30), 1)])
            score = rng.randint(0, 999)
            if not name or decision == "UNKNOWN" or (decision == "APPROVE" and rate is None):
                with self.assertRaises(ValueError):
                    format_credit_report(name, score, "FAIR", decision, rate)
                continue
            report = format_credit_report(name, score, "FAIR", decision, rate)
            lines = report.split("\n")
            self.assertEqual(len(lines), 4)
            self.assertIn(name, lines[1])
            self.assertIn(str(score), lines[2])


class TestPortfolioStatistics(unittest.TestCase):
    """US-36: oracle = Python's own min / max / mean and approval count."""

    def test_random_portfolios(self):
        rng = random.Random(SEED)
        for _ in range(200):
            results = [{"score": rng.randint(0, 999), "decision": rng.choice(DECISIONS)}
                       for _ in range(rng.randint(1, 30))]
            scores = [r["score"] for r in results]
            stats = calculate_portfolio_statistics(results)
            self.assertEqual(stats["count"], len(results))
            self.assertEqual(stats["lowest_score"], min(scores))
            self.assertEqual(stats["highest_score"], max(scores))
            self.assertAlmostEqual(stats["average_score"], sum(scores) / len(scores), delta=0.051)
            approvals = sum(1 for r in results if r["decision"] == "APPROVE")
            self.assertAlmostEqual(stats["approval_rate"], approvals / len(results), delta=0.00051)


if __name__ == "__main__":
    unittest.main()
