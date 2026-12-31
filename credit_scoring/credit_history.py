"""Credit history factors: payments, utilisation, history length, searches,
defaults, bankruptcy and account mix.

Owner: Kashish Nihlani (kdn5)
User stories: US-10 to US-18

Every factor is turned into points (0-100) or a category, and US-18
combines them into a single credit history score.
"""

DEFAULT_CATEGORIES = ("CLEAN", "HISTORIC", "RECENT", "SEVERE")


class CreditHistoryScorer:
    """Credit history scoring rules (US-10 to US-18, kdn5).

    Every user story is one static method, so each piece of code has a
    "file -> class -> function" path.
    """

    @staticmethod
    def calculate_payment_history_score(on_time_payments, late_payments, missed_payments):
        """US-10: Score the applicant's repayment record (0-100).

        The score is the percentage of on-time payments minus 5 points per late
        payment and 15 points per missed payment, floored at 0. An applicant
        with no payment history gets a neutral 50.

        Raises ValueError if any count is negative.
        """
        if on_time_payments < 0 or late_payments < 0 or missed_payments < 0:
            raise ValueError("Payment counts cannot be negative")
        total = on_time_payments + late_payments + missed_payments
        if total == 0:
            return 50
        score = 100.0 * on_time_payments / total - 5 * late_payments - 15 * missed_payments
        if score < 0:
            return 0
        return round(score, 1)


    @staticmethod
    def calculate_credit_utilisation(total_balance, total_limit):
        """US-11: Return the credit utilisation ratio (balance / limit).

        With no credit limit and no balance the utilisation is 0.0. A balance on
        a zero limit is impossible and is rejected. Ratios above 1.0 (over the
        limit) are allowed.

        Raises ValueError for negative values or a balance with a zero limit.
        """
        if total_balance < 0 or total_limit < 0:
            raise ValueError("Balance and limit cannot be negative")
        if total_limit == 0:
            if total_balance > 0:
                raise ValueError("A balance cannot exist on a zero credit limit")
            return 0.0
        return round(total_balance / total_limit, 4)


    @staticmethod
    def score_credit_utilisation(utilisation):
        """US-12: Convert a utilisation ratio into points (0-100).

        <=10%: 100, <=30%: 80, <=50%: 60, <=75%: 30, <=100%: 10, over limit: 0.
        Raises ValueError for a negative ratio.
        """
        if utilisation < 0:
            raise ValueError("Utilisation cannot be negative")
        if utilisation <= 0.10:
            return 100
        if utilisation <= 0.30:
            return 80
        if utilisation <= 0.50:
            return 60
        if utilisation <= 0.75:
            return 30
        if utilisation <= 1.00:
            return 10
        return 0


    @staticmethod
    def score_credit_history_length(oldest_account_months, average_account_months):
        """US-13: Score the length of the applicant's credit history (0-100).

        Under 6 months of history scores 0. Otherwise the oldest account gives
        100 (10+ years), 75 (5+ years), 50 (2+ years) or 25, and an average
        account age under 12 months removes 15 points.

        Raises ValueError for negative ages or an average older than the oldest.
        """
        if oldest_account_months < 0 or average_account_months < 0:
            raise ValueError("Account ages cannot be negative")
        if average_account_months > oldest_account_months:
            raise ValueError("Average account age cannot exceed the oldest account age")
        if oldest_account_months < 6:
            return 0
        if oldest_account_months >= 120:
            points = 100
        elif oldest_account_months >= 60:
            points = 75
        elif oldest_account_months >= 24:
            points = 50
        else:
            points = 25
        if average_account_months < 12:
            points -= 15
        return points


    @staticmethod
    def calculate_enquiry_penalty(hard_searches_6m, months_since_last_search):
        """US-14: Penalty points for recent hard credit searches (0-50).

        No searches: 0. Up to 5 searches: 10 points each, more than 5: 50.
        If the last search was 3 or more months ago the penalty is halved.

        Raises ValueError for negative inputs.
        """
        if hard_searches_6m < 0 or months_since_last_search < 0:
            raise ValueError("Search counts and months cannot be negative")
        if hard_searches_6m == 0:
            return 0
        if hard_searches_6m <= 5:
            penalty = 10 * hard_searches_6m
        else:
            penalty = 50
        if months_since_last_search >= 3:
            penalty = penalty // 2
        return penalty


    @staticmethod
    def assess_default_record(defaults_count, months_since_last_adverse, has_ccj):
        """US-15: Classify the applicant's adverse credit record.

        Returns one of:
          "CLEAN"    - no defaults and no County Court Judgment (CCJ)
          "SEVERE"   - a CCJ registered in the last 72 months (6 years)
          "RECENT"   - 3+ defaults, or the latest adverse event under 12 months ago
          "HISTORIC" - older, isolated adverse events

        Raises ValueError for negative inputs.
        """
        if defaults_count < 0 or months_since_last_adverse < 0:
            raise ValueError("Defaults and months cannot be negative")
        if defaults_count == 0 and not has_ccj:
            return "CLEAN"
        if has_ccj and months_since_last_adverse < 72:
            return "SEVERE"
        if defaults_count >= 3 or months_since_last_adverse < 12:
            return "RECENT"
        return "HISTORIC"


    @staticmethod
    def check_bankruptcy_status(is_bankrupt, is_discharged, years_since_discharge):
        """US-16: Decide how a bankruptcy record affects lending.

        "BLOCK"     - undischarged bankrupt (cannot lend)
        "HIGH_RISK" - discharged less than 6 years ago
        "CLEAR"     - never bankrupt, or discharged 6+ years ago (UK records
                      drop off the credit file after 6 years)

        Raises ValueError for negative years or a discharge without a bankruptcy.
        """
        if years_since_discharge < 0:
            raise ValueError("Years since discharge cannot be negative")
        if is_discharged and not is_bankrupt:
            raise ValueError("Cannot be discharged without a bankruptcy record")
        if not is_bankrupt:
            return "CLEAR"
        if not is_discharged:
            return "BLOCK"
        if years_since_discharge < 6:
            return "HIGH_RISK"
        return "CLEAR"


    @staticmethod
    def calculate_account_mix_score(credit_cards, loans, mortgages):
        """US-17: Score the variety of credit types held (0-100).

        Holding 0 types scores 0, 1 type 50, 2 types 80 and all 3 types 100.
        Raises ValueError for negative counts.
        """
        if credit_cards < 0 or loans < 0 or mortgages < 0:
            raise ValueError("Account counts cannot be negative")
        types_held = 0
        if credit_cards > 0:
            types_held += 1
        if loans > 0:
            types_held += 1
        if mortgages > 0:
            types_held += 1
        return (0, 50, 80, 100)[types_held]


    @staticmethod
    def calculate_credit_history_score(payment_score, utilisation_score, length_score,
                                       enquiry_penalty, default_category):
        """US-18: Combine the credit history factors into one score (0-100).

        Weighted sum: 45% payment history, 30% utilisation, 25% history length,
        minus 20% of the enquiry penalty. Adverse records then adjust it:
        SEVERE caps the score at 20, RECENT removes 25 and HISTORIC removes 10.
        The result is floored at 0.

        Raises ValueError for factor scores outside 0-100, a negative penalty or
        an unknown default category.
        """
        for value in (payment_score, utilisation_score, length_score):
            if value < 0 or value > 100:
                raise ValueError("Factor scores must be between 0 and 100")
        if enquiry_penalty < 0:
            raise ValueError("Enquiry penalty cannot be negative")
        score = (0.45 * payment_score + 0.30 * utilisation_score
                 + 0.25 * length_score - 0.2 * enquiry_penalty)
        if default_category == "SEVERE":
            if score > 20:
                score = 20
        elif default_category == "RECENT":
            score -= 25
        elif default_category == "HISTORIC":
            score -= 10
        elif default_category != "CLEAN":
            raise ValueError("Unknown default category: " + str(default_category))
        if score < 0:
            score = 0
        return round(score, 1)
