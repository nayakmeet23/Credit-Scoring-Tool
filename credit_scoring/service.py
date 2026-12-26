"""End-to-end credit assessment that wires the four modules together.

This is the shared "backbone" built in Sprint 0 by the whole team. Each
step calls a function owned by one team member.
"""

from credit_scoring import affordability, applicant, credit_history, decision

STRESS_BUFFER_PERCENT = 20


def assess_application(record, profile, loan_request):
    """Run a full credit assessment and return a result dictionary.

    record       - registered applicant (needs first_name, last_name,
                   residential_status, years_at_address)
    profile      - financial profile (income, payments, credit accounts...)
    loan_request - {"amount": ..., "term_months": ...}
    """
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
    stability = round(
        0.4 * applicant.ApplicantManager.score_residential_stability(
            record["residential_status"], record["years_at_address"])
        + 0.4 * affordability.AffordabilityCalculator.score_employment_stability(
            profile["employment_type"], profile["months_in_role"])
        + 0.2 * mix, 1)
    stability = min(100, stability)

    # Score, price and decide (sdgc1)
    score = decision.LendingDecisionEngine.calculate_overall_score(
        history_score, affordability.AffordabilityCalculator.score_debt_to_income(dti), stability)
    band = decision.LendingDecisionEngine.assign_risk_band(score)
    rate = decision.LendingDecisionEngine.determine_interest_rate(
        band, loan_request["amount"], loan_request["term_months"])
    if rate is None:
        monthly_payment = None
        affordability_status = "UNAFFORDABLE"
    else:
        monthly_payment = affordability.AffordabilityCalculator.calculate_monthly_repayment(
            loan_request["amount"], rate, loan_request["term_months"])
        affordability_status = affordability.AffordabilityCalculator.assess_affordability(
            monthly_payment, max_payment, dti)
    outcome = decision.LendingDecisionEngine.make_lending_decision(
        score, affordability_status, bankruptcy, default_category)
    reasons = []
    if outcome == "DECLINE":
        reasons = decision.LendingDecisionEngine.generate_decline_reasons(score, dti, default_category)
    name = record["first_name"] + " " + record["last_name"]
    return {
        "score": score,
        "risk_band": band,
        "decision": outcome,
        "interest_rate": rate,
        "monthly_payment": monthly_payment,
        "affordability": affordability_status,
        "income_check": income_check,
        "max_loan_amount": decision.LendingDecisionEngine.calculate_max_loan_amount(
            band, profile["annual_income"], profile.get("existing_unsecured_debt", 0)),
        "decline_reasons": reasons,
        "report": decision.LendingDecisionEngine.format_credit_report(
            name, score, band, outcome, rate if outcome == "APPROVE" else None),
    }
