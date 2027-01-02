"""Simple text menu for the Credit Scoring Tool (no GUI needed).

Run with:  python main.py
"""

import datetime
import os

from credit_scoring import applicant, decision, service

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "data", "applicants.json")

MENU = """
========== CREDIT SCORING TOOL ==========
1. Register a new applicant
2. List applicants
3. Run a credit assessment
4. Update applicant details
5. Override a decision (underwriter)
6. Portfolio statistics
7. Save and exit
"""

def upper_text(raw):
    """Cast for code words such as EMPLOYED, so 'employed' is accepted too."""
    return raw.strip().upper()


PROFILE_PROMPTS = [
    ("annual_income", "Annual gross income (GBP)", float),
    ("employment_status", "Employment status (EMPLOYED/SELF_EMPLOYED/RETIRED/STUDENT/UNEMPLOYED)",
     upper_text),
    ("employment_type", "Contract type (PERMANENT/CONTRACT/SELF_EMPLOYED/TEMPORARY/RETIRED)",
     upper_text),
    ("months_in_role", "Months in current role", int),
    ("on_time_payments", "On-time payments (last 24 months)", int),
    ("late_payments", "Late payments", int),
    ("missed_payments", "Missed payments", int),
    ("total_balance", "Total credit card balance", float),
    ("total_limit", "Total credit limit", float),
    ("oldest_account_months", "Age of oldest account (months)", int),
    ("average_account_months", "Average account age (months)", int),
    ("hard_searches_6m", "Hard credit searches in last 6 months", int),
    ("months_since_last_search", "Months since last search", int),
    ("defaults_count", "Number of defaults", int),
    ("months_since_last_adverse", "Months since last default/CCJ", int),
    ("has_ccj", "County Court Judgment? (y/n)", bool),
    ("is_bankrupt", "Ever bankrupt? (y/n)", bool),
    ("is_discharged", "Bankruptcy discharged? (y/n)", bool),
    ("years_since_discharge", "Years since discharge (0 if none)", int),
    ("credit_cards", "Number of credit cards", int),
    ("loans", "Number of loans", int),
    ("mortgages", "Number of mortgages", int),
    ("housing_cost", "Monthly rent/mortgage", float),
    ("monthly_debt_payments", "Monthly debt repayments", float),
    ("existing_unsecured_debt", "Existing unsecured debt, e.g. loans and cards (GBP)", float),
    ("dependants", "Number of dependants", int),
]


def ask(prompt, cast=str, input_func=input):
    """Ask until the user gives a value of the right type."""
    while True:
        raw = input_func(prompt + ": ").strip()
        try:
            if cast is bool:
                return raw.lower() in ("y", "yes", "true", "1")
            return cast(raw)
        except ValueError:
            print("  Please enter a valid value.")


def register(registry, input_func=input):
    data = {
        "first_name": ask("First name", str, input_func),
        "last_name": ask("Last name", str, input_func),
        "email": ask("E-mail", str, input_func),
        "age": ask("Age", int, input_func),
        "postcode": ask("Postcode", str, input_func),
        "loan_term_years": ask("Requested loan term (years)", int, input_func),
        "residential_status": ask("Residential status (HOMEOWNER/MORTGAGE/RENTING/WITH_PARENTS)",
                                  str, input_func).upper(),
        "years_at_address": ask("Years at current address", int, input_func),
    }
    # US-06 does not check these two fields, so check them with US-05 before registering
    applicant.ApplicantManager.score_residential_stability(data["residential_status"],
                                                           data["years_at_address"])
    applicant_id = applicant.ApplicantManager.register_applicant(registry, data)
    print("Registered applicant " + applicant_id)
    return applicant_id


def list_applicants(registry):
    if not registry:
        print("No applicants registered yet.")
        return
    for applicant_id, record in sorted(registry.items()):
        last = record.get("last_assessment")
        status = "{} ({})".format(last["decision"], last["score"]) if last else "not assessed"
        print("{:<12} {:<25} {}".format(applicant_id,
                                         record["first_name"] + " " + record["last_name"], status))


def assess(registry, input_func=input):
    applicant_id = ask("Applicant id", str, input_func).upper()
    if applicant_id not in registry:
        print("Unknown applicant.")
        return None
    record = registry[applicant_id]
    profile = record.get("financial_profile") or ask_profile(input_func)
    loan = {
        "amount": ask("Loan amount (1,000 - 50,000)", float, input_func),
        "term_months": ask("Term in months (12 - 84)", int, input_func),
    }
    result = service.assess_application(record, profile, loan)
    # The profile is kept only once an assessment has worked, so a wrong answer
    # can be corrected by simply running the assessment again.
    record["financial_profile"] = profile
    record["last_assessment"] = {"score": result["score"], "decision": result["decision"],
                                 "system_decision": result["decision"]}
    print()
    print(result["report"])
    if result["decline_reasons"]:
        print("Reasons: " + ", ".join(result["decline_reasons"]))
    if result["referral_reasons"]:
        print("Referred because: " + ", ".join(result["referral_reasons"]))
    if result["decision"] != "DECLINE":
        print("Maximum loan available: GBP {:,}".format(result["max_loan_amount"]))
    return result


def ask_profile(input_func=input):
    """Ask the financial profile questions. No contract questions for the unemployed or students."""
    profile = {}
    for key, text, cast in PROFILE_PROMPTS:
        if key in ("employment_type", "months_in_role") and \
                profile.get("employment_status") in service.NO_CONTRACT_STATUSES:
            profile[key] = "NONE" if key == "employment_type" else 0
            continue
        profile[key] = ask(text, cast, input_func)
    return profile


def update(registry, input_func=input):
    applicant_id = ask("Applicant id", str, input_func).upper()
    field = ask("Field (email/postcode/residential_status/years_at_address)", str, input_func)
    value = ask("New value", str, input_func)
    if field == "years_at_address":
        value = int(value)
    if field == "email":
        # US-09 does not look at other applicants, so refuse an e-mail that is already in use
        for other_id, other in registry.items():
            if other_id != applicant_id and other.get("email", "").lower() == value.strip().lower():
                raise ValueError("E-mail already used by applicant " + other_id)
    applicant.ApplicantManager.update_applicant_details(registry, applicant_id, field, value)
    print("Updated.")


def override(registry, input_func=input):
    applicant_id = ask("Applicant id", str, input_func).upper()
    record = registry.get(applicant_id)
    if not record or "last_assessment" not in record:
        print("Applicant has not been assessed yet.")
        return
    last = record["last_assessment"]
    new_decision = ask("New decision (APPROVE/REFER/DECLINE)", str, input_func).upper()
    level = ask("Your underwriter level (1-3)", int, input_func)
    reason = ask("Reason", str, input_func)
    # Permission is always checked against the automated decision, so two
    # level-2 overrides (DECLINE -> REFER -> APPROVE) cannot get round the
    # level-3 rule for approving a declined loan.
    system_decision = last.get("system_decision", last["decision"])
    last["decision"] = decision.LendingDecisionEngine.apply_manual_override(
        system_decision, new_decision, level, reason)
    last["system_decision"] = system_decision
    last["override"] = {"from": system_decision, "to": last["decision"], "level": level,
                        "reason": reason.strip(), "date": datetime.date.today().isoformat()}
    print("Decision is now " + last["decision"])


def statistics(registry):
    results = [r["last_assessment"] for r in registry.values() if "last_assessment" in r]
    if not results:
        print("No assessments yet.")
        return
    stats = decision.LendingDecisionEngine.calculate_portfolio_statistics(results)
    for key, value in stats.items():
        print("{:<15} {}".format(key, value))


def run(data_file=DATA_FILE, input_func=input):
    try:
        registry = applicant.ApplicantManager.load_applicants(data_file)
    except ValueError as error:
        # Keep the damaged file for inspection instead of crashing or overwriting it
        backup = data_file + ".corrupted"
        os.replace(data_file, backup)
        print("Could not read {} ({}). It was moved to {} and an empty registry "
              "was started.".format(data_file, error, backup))
        registry = {}
    print("Loaded {} applicant(s) from {}".format(len(registry), data_file))
    actions = {
        "1": lambda: register(registry, input_func),
        "2": lambda: list_applicants(registry),
        "3": lambda: assess(registry, input_func),
        "4": lambda: update(registry, input_func),
        "5": lambda: override(registry, input_func),
        "6": lambda: statistics(registry),
    }
    while True:
        print(MENU)
        choice = input_func("Choose an option: ").strip()
        if choice == "7":
            count = applicant.ApplicantManager.save_applicants(registry, data_file)
            print("Saved {} applicant(s). Goodbye!".format(count))
            return registry
        action = actions.get(choice)
        if action is None:
            print("Please choose 1-7.")
            continue
        try:
            action()
        except (ValueError, PermissionError) as error:
            print("Error: {}".format(error))
