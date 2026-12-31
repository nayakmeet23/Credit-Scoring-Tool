"""Income, employment and affordability checks.

Owner: Shivleela Kadamanchi (sk1188)
User stories: US-19 to US-27

Tax and National Insurance use simplified UK rules (England, 2026/27
thresholds) - good enough for a credit decision, not for payroll.
"""

EMPLOYMENT_STATUSES = ("EMPLOYED", "SELF_EMPLOYED", "RETIRED", "STUDENT", "UNEMPLOYED")
MAX_ANNUAL_INCOME = 10000000

PERSONAL_ALLOWANCE = 12570
TAPER_THRESHOLD = 100000
BASIC_BAND = 37700                 # taxable income taxed at 20%
ADDITIONAL_RATE_THRESHOLD = 125140  # taxable income above this is taxed at 45%
NI_LOWER = 12570
NI_UPPER = 50270

EMPLOYMENT_BASE_POINTS = {
    "PERMANENT": 60,
    "CONTRACT": 40,
    "SELF_EMPLOYED": 35,
    "TEMPORARY": 20,
    "RETIRED": 70,
}

MAX_DTI = 10.0
LIVING_COST_SINGLE = 750
LIVING_COST_PER_DEPENDANT = 300
MAX_DEPENDANTS = 10
MIN_LENDABLE_PAYMENT = 25


class AffordabilityCalculator:
    """Income and affordability calculations (US-19 to US-27, sk1188).

    Every user story is one static method, so each piece of code has a
    "file -> class -> function" path.
    """

    @staticmethod
    def validate_annual_income(annual_income, employment_status):
        """US-19: Check that a declared income is believable for the job status.

        Returns "VALID", "VERIFY" (payslips/accounts needed) or "INVALID".
        Unemployed applicants declaring over 20,000, employed or self-employed
        applicants declaring under 1,000, and self-employed applicants declaring
        over 150,000 must be verified.

        Raises ValueError for an unknown employment status.
        """
        if employment_status not in EMPLOYMENT_STATUSES:
            raise ValueError("Unknown employment status: " + str(employment_status))
        if annual_income < 0 or annual_income > MAX_ANNUAL_INCOME:
            return "INVALID"
        if employment_status == "UNEMPLOYED" and annual_income > 20000:
            return "VERIFY"
        if employment_status in ("EMPLOYED", "SELF_EMPLOYED") and annual_income < 1000:
            return "VERIFY"
        if employment_status == "SELF_EMPLOYED" and annual_income > 150000:
            return "VERIFY"
        return "VALID"


    @staticmethod
    def calculate_monthly_net_income(annual_gross):
        """US-20: Estimate monthly take-home pay from annual gross salary.

        Income tax: personal allowance 12,570 (reduced by 1 for every 2 earned
        over 100,000), 20% on the first 37,700 of taxable income, 40% up to
        125,140 and 45% above. National Insurance: 8% between 12,570 and 50,270
        and 2% above.

        Raises ValueError for a negative salary.
        """
        if annual_gross < 0:
            raise ValueError("Salary cannot be negative")
        allowance = PERSONAL_ALLOWANCE
        if annual_gross > TAPER_THRESHOLD:
            allowance = max(0, PERSONAL_ALLOWANCE - (annual_gross - TAPER_THRESHOLD) / 2)
        taxable = max(0, annual_gross - allowance)
        if taxable <= BASIC_BAND:
            tax = 0.20 * taxable
        elif taxable <= ADDITIONAL_RATE_THRESHOLD:
            tax = 0.20 * BASIC_BAND + 0.40 * (taxable - BASIC_BAND)
        else:
            tax = (0.20 * BASIC_BAND + 0.40 * (ADDITIONAL_RATE_THRESHOLD - BASIC_BAND)
                   + 0.45 * (taxable - ADDITIONAL_RATE_THRESHOLD))
        if annual_gross <= NI_LOWER:
            national_insurance = 0
        elif annual_gross <= NI_UPPER:
            national_insurance = 0.08 * (annual_gross - NI_LOWER)
        else:
            national_insurance = 0.08 * (NI_UPPER - NI_LOWER) + 0.02 * (annual_gross - NI_UPPER)
        return round((annual_gross - tax - national_insurance) / 12, 2)


    @staticmethod
    def score_employment_stability(employment_type, months_in_role):
        """US-21: Score job stability (0-100).

        Base points by contract type; retired applicants keep their base. Others
        gain 30 points after 36 months, 15 after 12 months, or lose 15 under 3
        months. Self-employed applicants trading under 24 months lose 10 more.
        The result is floored at 0.

        Raises ValueError for negative months or an unknown type.
        """
        if months_in_role < 0:
            raise ValueError("Months in role cannot be negative")
        if employment_type not in EMPLOYMENT_BASE_POINTS:
            raise ValueError("Unknown employment type: " + str(employment_type))
        points = EMPLOYMENT_BASE_POINTS[employment_type]
        if employment_type == "RETIRED":
            return points
        if months_in_role >= 36:
            points += 30
        elif months_in_role >= 12:
            points += 15
        elif months_in_role < 3:
            points -= 15
        if employment_type == "SELF_EMPLOYED" and months_in_role < 24:
            points -= 10
        return max(0, points)


    @staticmethod
    def calculate_debt_to_income_ratio(monthly_debt_payments, gross_monthly_income):
        """US-22: Debt-to-income ratio (monthly debts / gross monthly income).

        No income and no debt gives 0.0; debt with no income, or any ratio above
        10, is capped at 10.0.

        Raises ValueError for negative amounts.
        """
        if monthly_debt_payments < 0 or gross_monthly_income < 0:
            raise ValueError("Amounts cannot be negative")
        if gross_monthly_income == 0:
            if monthly_debt_payments == 0:
                return 0.0
            return MAX_DTI
        ratio = monthly_debt_payments / gross_monthly_income
        if ratio > MAX_DTI:
            return MAX_DTI
        return round(ratio, 4)


    @staticmethod
    def score_debt_to_income(dti):
        """US-23: Convert a debt-to-income ratio into points (0-100).

        <20%: 100, <35%: 75, <45%: 45, <60%: 20, 60%+: 0.
        Raises ValueError for a negative ratio.
        """
        if dti < 0:
            raise ValueError("Debt-to-income ratio cannot be negative")
        if dti < 0.20:
            return 100
        if dti < 0.35:
            return 75
        if dti < 0.45:
            return 45
        if dti < 0.60:
            return 20
        return 0


    @staticmethod
    def calculate_disposable_income(net_monthly_income, housing_cost, monthly_debt_payments,
                                    dependants):
        """US-24: Money left each month after housing, debts and living costs.

        Living costs start at 750 for the household. The loop adds 300 for each
        of the first two dependants and 200 for every dependant after that. The result can be
        negative.

        Raises ValueError for negative amounts or dependants outside 0-10.
        """
        if net_monthly_income < 0 or housing_cost < 0 or monthly_debt_payments < 0:
            raise ValueError("Amounts cannot be negative")
        if dependants < 0 or dependants > MAX_DEPENDANTS:
            raise ValueError("Dependants must be between 0 and 10")
        living_costs = LIVING_COST_SINGLE
        for child in range(dependants):
            if child < 2:
                living_costs += LIVING_COST_PER_DEPENDANT
            else:
                living_costs += LIVING_COST_PER_DEPENDANT - 100
        return round(net_monthly_income - housing_cost - monthly_debt_payments - living_costs, 2)


    @staticmethod
    def calculate_max_affordable_payment(disposable_income, buffer_percent):
        """US-25: Largest monthly repayment the applicant can afford.

        A stress buffer (0-50%) of disposable income is kept back. Results under
        25 are treated as 0 because the loan would be too small to offer.

        Raises ValueError for a buffer outside 0-50%.
        """
        if buffer_percent < 0 or buffer_percent > 50:
            raise ValueError("Buffer must be between 0 and 50 percent")
        if disposable_income <= 0:
            return 0.0
        affordable = disposable_income * (1 - buffer_percent / 100.0)
        if affordable < MIN_LENDABLE_PAYMENT:
            return 0.0
        return round(affordable, 2)


    @staticmethod
    def calculate_monthly_repayment(principal, annual_rate_percent, term_months):
        """US-26: Monthly repayment of an amortising loan.

        payment = P * r / (1 - (1 + r) ** -n), where r is the monthly rate and n
        the number of months. A 0% loan is simply P / n.

        Raises ValueError for a non-positive principal or term, or a rate outside
        0-100%.
        """
        if principal <= 0 or term_months <= 0:
            raise ValueError("Principal and term must be positive")
        if annual_rate_percent < 0 or annual_rate_percent > 100:
            raise ValueError("Rate must be between 0 and 100 percent")
        if annual_rate_percent == 0:
            return round(principal / term_months, 2)
        monthly_rate = annual_rate_percent / 100.0 / 12
        payment = principal * monthly_rate / (1 - (1 + monthly_rate) ** -term_months)
        return round(payment, 2)


    @staticmethod
    def assess_affordability(requested_payment, max_affordable_payment, dti):
        """US-27: Decide whether the requested repayment is affordable.

        "UNAFFORDABLE" - DTI of 60%+ or the payment exceeds the affordable maximum
        "AFFORDABLE"   - payment within 80% of the maximum and DTI under 35%
        "STRETCHED"    - affordable, but with little headroom

        Raises ValueError for a non-positive payment or negative values.
        """
        if requested_payment <= 0 or max_affordable_payment < 0 or dti < 0:
            raise ValueError("Invalid affordability inputs")
        if dti >= 0.60:
            return "UNAFFORDABLE"
        if requested_payment <= max_affordable_payment * 0.8 and dti < 0.35:
            return "AFFORDABLE"
        if requested_payment <= max_affordable_payment:
            return "STRETCHED"
        return "UNAFFORDABLE"
