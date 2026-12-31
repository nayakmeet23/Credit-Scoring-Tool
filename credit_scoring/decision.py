"""Overall score, risk banding, pricing, lending decisions and reporting.

Owner: Sai Deekshith Goud Chenagani (sdgc1)
User stories: US-28 to US-36

The overall score uses a 0-999 scale (similar to UK credit reference
agencies) and is built from the three 0-100 factor scores produced by the
other modules.
"""

DECISIONS = ("APPROVE", "REFER", "DECLINE")

BASE_RATES = {"EXCELLENT": 5.9, "GOOD": 8.9, "FAIR": 13.9, "POOR": 21.9}
LOAN_MULTIPLIERS = {"EXCELLENT": 0.6, "GOOD": 0.45, "FAIR": 0.3, "POOR": 0.15}

MIN_LOAN = 1000
MAX_LOAN = 50000
MIN_TERM_MONTHS = 12
MAX_TERM_MONTHS = 84


class LendingDecisionEngine:
    """Scoring, pricing and lending decisions (US-28 to US-36, sdgc1).

    Every user story is one static method, so each piece of code has a
    "file -> class -> function" path.
    """

    @staticmethod
    def calculate_overall_score(credit_history_score, affordability_score, stability_score):
        """US-28: Combine the three factor scores into a 0-999 credit score.

        Weighting: 50% credit history, 30% affordability, 20% stability. A very
        poor credit history (under 20) caps the weighted score at 40 so good
        affordability cannot hide bad history.

        Raises ValueError for any factor outside 0-100.
        """
        for value in (credit_history_score, affordability_score, stability_score):
            if value < 0 or value > 100:
                raise ValueError("Factor scores must be between 0 and 100")
        weighted = 0.5 * credit_history_score + 0.3 * affordability_score + 0.2 * stability_score
        if credit_history_score < 20 and weighted > 40:
            weighted = 40
        return int(round(weighted * 9.99))


    @staticmethod
    def assign_risk_band(score):
        """US-29: Map a 0-999 score to a risk band.

        881+: EXCELLENT, 721+: GOOD, 561+: FAIR, 421+: POOR, below: VERY_POOR.
        Raises ValueError for a score outside 0-999.
        """
        if score < 0 or score > 999:
            raise ValueError("Score must be between 0 and 999")
        if score >= 881:
            return "EXCELLENT"
        if score >= 721:
            return "GOOD"
        if score >= 561:
            return "FAIR"
        if score >= 421:
            return "POOR"
        return "VERY_POOR"


    @staticmethod
    def determine_interest_rate(risk_band, loan_amount, term_months):
        """US-30: Price the loan (APR %) from the risk band and loan shape.

        Base rate by band; loans under 5,000 add 2.0, loans of 25,000+ take off
        0.5, and terms over 60 months add 1.0. VERY_POOR applicants are not
        offered a rate (None).

        Raises ValueError for an unknown band, an amount outside 1,000-50,000 or
        a term outside 12-84 months.
        """
        if risk_band == "VERY_POOR":
            return None
        if risk_band not in BASE_RATES:
            raise ValueError("Unknown risk band: " + str(risk_band))
        if loan_amount < MIN_LOAN or loan_amount > MAX_LOAN:
            raise ValueError("Loan amount must be between 1,000 and 50,000")
        if term_months < MIN_TERM_MONTHS or term_months > MAX_TERM_MONTHS:
            raise ValueError("Term must be between 12 and 84 months")
        rate = BASE_RATES[risk_band]
        if loan_amount < 5000:
            rate += 2.0
        elif loan_amount >= 25000:
            rate -= 0.5
        if term_months > 60:
            rate += 1.0
        return round(rate, 1)


    @staticmethod
    def make_lending_decision(score, affordability_status, bankruptcy_status, default_category):
        """US-31: Make the automated lending decision.

        DECLINE  - undischarged bankruptcy (BLOCK), a SEVERE default record,
                   an UNAFFORDABLE loan, or a score under 561
        APPROVE  - score 721+, AFFORDABLE and bankruptcy status CLEAR
        REFER    - everything else (manual underwriting)

        Raises ValueError for a score outside 0-999.
        """
        if score < 0 or score > 999:
            raise ValueError("Score must be between 0 and 999")
        if bankruptcy_status == "BLOCK" or default_category == "SEVERE":
            return "DECLINE"
        if affordability_status == "UNAFFORDABLE":
            return "DECLINE"
        if score >= 721 and affordability_status == "AFFORDABLE" and bankruptcy_status == "CLEAR":
            return "APPROVE"
        if score >= 561:
            return "REFER"
        return "DECLINE"


    @staticmethod
    def calculate_max_loan_amount(risk_band, annual_income, existing_unsecured_debt):
        """US-32: Largest loan that can be offered, rounded down to the nearest 100.

        Limit = income x band multiplier - existing unsecured debt, capped at
        50,000. Limits under 1,000 (and VERY_POOR applicants) get 0.

        Raises ValueError for negative amounts or an unknown band.
        """
        if annual_income < 0 or existing_unsecured_debt < 0:
            raise ValueError("Amounts cannot be negative")
        if risk_band == "VERY_POOR":
            return 0
        if risk_band not in LOAN_MULTIPLIERS:
            raise ValueError("Unknown risk band: " + str(risk_band))
        limit = annual_income * LOAN_MULTIPLIERS[risk_band] - existing_unsecured_debt
        if limit < MIN_LOAN:
            return 0
        if limit > MAX_LOAN:
            return MAX_LOAN
        return int(limit // 100 * 100)


    @staticmethod
    def apply_manual_override(system_decision, override_decision, underwriter_level, reason):
        """US-33: Let an underwriter override the automated decision.

        A reason of at least 10 characters is always required. Overrides need
        level 2+, and turning a DECLINE into an APPROVE needs level 3 (senior).
        Keeping the same decision is always allowed.

        Raises ValueError for invalid decisions, level or reason, and
        PermissionError when the underwriter's level is too low.
        """
        if system_decision not in DECISIONS or override_decision not in DECISIONS:
            raise ValueError("Unknown decision")
        if underwriter_level < 1 or underwriter_level > 3:
            raise ValueError("Underwriter level must be 1, 2 or 3")
        if not reason or len(reason.strip()) < 10:
            raise ValueError("A reason of at least 10 characters is required")
        if override_decision == system_decision:
            return system_decision
        if system_decision == "DECLINE" and override_decision == "APPROVE" and underwriter_level < 3:
            raise PermissionError("Only a level 3 underwriter can approve a declined application")
        if underwriter_level < 2:
            raise PermissionError("Overrides need a level 2 underwriter or above")
        return override_decision


    @staticmethod
    def generate_decline_reasons(score, dti, default_category):
        """US-34: List the reason codes behind a decline, for the applicant letter.

        LOW_CREDIT_SCORE (score under 561), HIGH_DEBT_TO_INCOME (DTI 45%+) and
        ADVERSE_CREDIT_HISTORY (RECENT or SEVERE defaults). If none applies the
        decline was caused by lending policy (POLICY_RULES).
        """
        reasons = []
        if score < 561:
            reasons.append("LOW_CREDIT_SCORE")
        if dti >= 0.45:
            reasons.append("HIGH_DEBT_TO_INCOME")
        if default_category in ("RECENT", "SEVERE"):
            reasons.append("ADVERSE_CREDIT_HISTORY")
        if not reasons:
            reasons.append("POLICY_RULES")
        return reasons


    @staticmethod
    def format_credit_report(applicant_name, score, risk_band, decision, interest_rate):
        """US-35: Produce the plain-text credit assessment report.

        Approved reports must include the interest rate.
        Raises ValueError for a missing name, an unknown decision or an approval
        without a rate.
        """
        if not applicant_name:
            raise ValueError("Applicant name is required")
        if decision not in DECISIONS:
            raise ValueError("Unknown decision: " + str(decision))
        lines = [
            "CREDIT ASSESSMENT REPORT",
            "Applicant: " + applicant_name,
            "Score: {} / 999 ({})".format(score, risk_band),
        ]
        if decision == "APPROVE":
            if interest_rate is None:
                raise ValueError("An approved application needs an interest rate")
            lines.append("Decision: APPROVED at {:.1f}% APR".format(interest_rate))
        elif decision == "REFER":
            lines.append("Decision: REFERRED for manual underwriting")
        else:
            lines.append("Decision: DECLINED")
        return "\n".join(lines)


    @staticmethod
    def calculate_portfolio_statistics(results):
        """US-36: Summarise a list of assessment results.

        Each result is a dict with "score" and "decision". Returns the count,
        average, lowest and highest score and the approval rate.

        Raises ValueError for an empty list.
        """
        if not results:
            raise ValueError("At least one result is required")
        total = 0
        approved = 0
        lowest = None
        highest = None
        for result in results:
            score = result["score"]
            total += score
            if lowest is None or score < lowest:
                lowest = score
            if highest is None or score > highest:
                highest = score
            if result["decision"] == "APPROVE":
                approved += 1
        count = len(results)
        return {
            "count": count,
            "average_score": round(total / count, 1),
            "lowest_score": lowest,
            "highest_score": highest,
            "approval_rate": round(approved / count, 3),
        }
