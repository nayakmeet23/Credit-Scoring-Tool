"""End-to-end credit assessment that wires the four modules together.

This is the shared "backbone" built in Sprint 0 by the whole team. Each
step calls a function owned by one team member.
"""

import math

from credit_scoring import affordability, applicant, credit_history, decision

STRESS_BUFFER_PERCENT = 20
# Applicants with no employment contract: their stability score for employment is 0
NO_CONTRACT_STATUSES = ("UNEMPLOYED", "STUDENT")


def assess_application(record, profile, loan_request):
    """Run a full credit assessment and return a result dictionary.

    record       - registered applicant (needs first_name, last_name,
                   residential_status, years_at_address)
    profile      - financial profile (income, payments, credit accounts...)
    loan_request - {"amount": ..., "term_months": ...}

    Raises ValueError for a loan outside 1,000-50,000 / 12-84 months, for an
    applicant who would be too old at the end of this loan term, and for an
    invalid declared income.
    """
    amount = loan_request["amount"]
    term_months = loan_request["term_months"]
    if amount < decision.MIN_LOAN or amount > decision.MAX_LOAN:
        raise ValueError("Loan amount must be between 1,000 and 50,000")
    if term_months < decision.MIN_TERM_MONTHS or term_months > decision.MAX_TERM_MONTHS:
        raise ValueError("Term must be between 12 and 84 months")
    # The age rule (US-01) is checked again against the term actually requested
    if "age" in record:
        term_years = math.ceil(term_months / 12.0)
        age_check = applicant.ApplicantManager.validate_applicant_age(record["age"], term_years)
        if age_check != "VALID":
            raise ValueError("Applicant is not eligible for a {}-month loan ({})".format(
                term_months, age_check))

    # Credit history (kdn5)
    payment = credit_history.CreditHistoryScorer.calculate_payment_history_score(
        profile["on_time_payments"], profile["late_payments"], profile["missed_payments"])
    utilisation = credit_history.CreditHistoryScorer.calculate_credit_utilisation(
        profile["total_balance"], profile["total_limit"])
    length = credit_history.CreditHistoryScorer.score_credit_history_length(
        profile["oldest_account_months"], profile["average_account_months"])
    penalty = credit_history.CreditHistoryScorer.calculate_enquiry_penalty(
        profile["hard_searches_6m"], profile["months_since_last_search"])
    default_category = credit_history.CreditHistoryScorer.assess_default_record(
        profile["defaults_count"], profile["months_since_last_adverse"], profile["has_ccj"])
    bankruptcy = credit_history.CreditHistoryScorer.check_bankruptcy_status(
        profile["is_bankrupt"], profile["is_discharged"], profile["years_since_discharge"])
    mix = credit_history.CreditHistoryScorer.calculate_account_mix_score(
        profile["credit_cards"], profile["loans"], profile["mortgages"])
    history_score = credit_history.CreditHistoryScorer.calculate_credit_history_score(
        payment, credit_history.CreditHistoryScorer.score_credit_utilisation(utilisation), length,
        penalty, default_category)

    # Affordability and stability (sk1188 + mkn12)
    income_check = affordability.AffordabilityCalculator.validate_annual_income(
        profile["annual_income"], profile["employment_status"])
    if income_check == "INVALID":
        raise ValueError("Declared income is not valid")
    net_monthly = affordability.AffordabilityCalculator.calculate_monthly_net_income(profile["annual_income"])
    dti = affordability.AffordabilityCalculator.calculate_debt_to_income_ratio(
        profile["monthly_debt_payments"], profile["annual_income"] / 12.0)
    disposable = affordability.AffordabilityCalculator.calculate_disposable_income(
        net_monthly, profile["housing_cost"], profile["monthly_debt_payments"],
        profile["dependants"])
    max_payment = affordability.AffordabilityCalculator.calculate_max_affordable_payment(
        disposable, STRESS_BUFFER_PERCENT)
    if profile["employment_status"] in NO_CONTRACT_STATUSES:
        employment_points = 0
    else:
        employment_points = affordability.AffordabilityCalculator.score_employment_stability(
            profile["employment_type"], profile["months_in_role"])
    stability = round(
        0.4 * applicant.ApplicantManager.score_residential_stability(
            record["residential_status"], record["years_at_address"])
        + 0.4 * employment_points
        + 0.2 * mix, 1)
    stability = min(100, stability)

    # Score, price and decide (sdgc1)
    score = decision.LendingDecisionEngine.calculate_overall_score(
        history_score, affordability.AffordabilityCalculator.score_debt_to_income(dti), stability)
    band = decision.LendingDecisionEngine.assign_risk_band(score)
    rate = decision.LendingDecisionEngine.determine_interest_rate(band, amount, term_months)
    if rate is None:
        monthly_payment = None
        affordability_status = "UNAFFORDABLE"
    else:
        monthly_payment = affordability.AffordabilityCalculator.calculate_monthly_repayment(
            amount, rate, term_months)
        affordability_status = affordability.AffordabilityCalculator.assess_affordability(
            monthly_payment, max_payment, dti)
    outcome = decision.LendingDecisionEngine.make_lending_decision(
        score, affordability_status, bankruptcy, default_category)
    max_loan = decision.LendingDecisionEngine.calculate_max_loan_amount(
        band, profile["annual_income"], profile.get("existing_unsecured_debt", 0))

    # An automatic approval needs checked income and an amount within the limit;
    # otherwise the case goes to an underwriter. Every referral says why.
    referral_reasons = []
    if outcome == "REFER":
        if score < 721:
            referral_reasons.append("SCORE_BELOW_AUTO_APPROVAL")
        if affordability_status == "STRETCHED":
            referral_reasons.append("STRETCHED_AFFORDABILITY")
        if bankruptcy == "HIGH_RISK":
            referral_reasons.append("RECENT_BANKRUPTCY")
    if outcome in ("APPROVE", "REFER"):
        if income_check == "VERIFY":
            referral_reasons.append("INCOME_NEEDS_VERIFICATION")
        if amount > max_loan:
            referral_reasons.append("AMOUNT_ABOVE_MAXIMUM")
        if referral_reasons:
            outcome = "REFER"

    reasons = []
    if outcome == "DECLINE":
        reasons = decision.LendingDecisionEngine.generate_decline_reasons(score, dti, default_category)
        specific = []
        if bankruptcy == "BLOCK":
            specific.append("UNDISCHARGED_BANKRUPTCY")
        if affordability_status == "UNAFFORDABLE":
            specific.append("UNAFFORDABLE_REPAYMENT")
        if specific:
            reasons = [r for r in reasons if r != "POLICY_RULES"] + specific
    name = record["first_name"] + " " + record["last_name"]
    return {
        "score": score,
        "risk_band": band,
        "decision": outcome,
        "interest_rate": rate,
        "monthly_payment": monthly_payment,
        "affordability": affordability_status,
        "income_check": income_check,
        "max_loan_amount": max_loan,
        "referral_reasons": referral_reasons,
        "decline_reasons": reasons,
        "report": decision.LendingDecisionEngine.format_credit_report(
            name, score, band, outcome, rate if outcome == "APPROVE" else None),
    }
