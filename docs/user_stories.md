# User stories

36 fixed-size user stories, 9 per member, 3 per member per sprint. Story points were estimated with Planning Poker (Fibonacci deck 1, 2, 3, 5, 8, 13).


## Sprint 0 - Setup and backbone (2026-12-26 to 2026-12-26) - team tasks

- T-01 Set up the repository, collaborators and GitHub Project board
- T-02 Estimate all 36 user stories with Planning Poker
- T-03 Commit the backbone: classes with empty story methods, test helpers, text menu

## Sprint 1 - Inputs and validation (2026-12-27 to 2026-12-28) - 52 points

| Id | Member | User story | Function (full path) | Points |
|---|---|---|---|---|
| US-01 | Meet Nayak (mkn12) | As a loan officer, I want the applicant's age checked against the loan term, so that we never lend to minors or past age 75 at maturity. | `credit_scoring/applicant.py::ApplicantManager::validate_applicant_age` | 3 |
| US-02 | Meet Nayak (mkn12) | As a loan officer, I want UK postcodes validated and stored in a standard format, so that addresses can be matched reliably. | `credit_scoring/applicant.py::ApplicantManager::normalise_uk_postcode` | 5 |
| US-03 | Meet Nayak (mkn12) | As an applicant, I want my e-mail address checked when I register, so that I receive my decision letter. | `credit_scoring/applicant.py::ApplicantManager::validate_email` | 5 |
| US-10 | Kashish Nihlani (kdn5) | As a credit analyst, I want the repayment record scored, so that reliable payers are rewarded. | `credit_scoring/credit_history.py::CreditHistoryScorer::calculate_payment_history_score` | 5 |
| US-11 | Kashish Nihlani (kdn5) | As a credit analyst, I want credit utilisation calculated from balances and limits, so that over-reliance on credit is visible. | `credit_scoring/credit_history.py::CreditHistoryScorer::calculate_credit_utilisation` | 3 |
| US-12 | Kashish Nihlani (kdn5) | As a credit analyst, I want utilisation converted into points by band, so that it can feed the credit history score. | `credit_scoring/credit_history.py::CreditHistoryScorer::score_credit_utilisation` | 5 |
| US-19 | Shivleela Kadamanchi (sk1188) | As an underwriter, I want declared income checked against employment status, so that suspicious incomes are flagged for verification. | `credit_scoring/affordability.py::AffordabilityCalculator::validate_annual_income` | 3 |
| US-20 | Shivleela Kadamanchi (sk1188) | As an underwriter, I want monthly take-home pay estimated from gross salary using UK tax bands, so that affordability uses real income. | `credit_scoring/affordability.py::AffordabilityCalculator::calculate_monthly_net_income` | 5 |
| US-21 | Shivleela Kadamanchi (sk1188) | As a credit analyst, I want employment stability scored, so that secure income is reflected in the score. | `credit_scoring/affordability.py::AffordabilityCalculator::score_employment_stability` | 5 |
| US-28 | Sai Deekshith Goud Chenagani (sdgc1) | As a credit analyst, I want the factor scores combined into a 0-999 credit score, so that applicants can be compared on one scale. | `credit_scoring/decision.py::LendingDecisionEngine::calculate_overall_score` | 5 |
| US-29 | Sai Deekshith Goud Chenagani (sdgc1) | As a risk manager, I want each score mapped to a risk band, so that policy rules can be applied per band. | `credit_scoring/decision.py::LendingDecisionEngine::assign_risk_band` | 3 |
| US-30 | Sai Deekshith Goud Chenagani (sdgc1) | As a pricing manager, I want the interest rate set from risk band, amount and term, so that pricing reflects risk. | `credit_scoring/decision.py::LendingDecisionEngine::determine_interest_rate` | 5 |

## Sprint 2 - Core scoring factors (2026-12-29 to 2026-12-30) - 52 points

| Id | Member | User story | Function (full path) | Points |
|---|---|---|---|---|
| US-04 | Meet Nayak (mkn12) | As a loan officer, I want every applicant to get a readable unique id, so that I can find their file quickly. | `credit_scoring/applicant.py::ApplicantManager::generate_applicant_id` | 2 |
| US-05 | Meet Nayak (mkn12) | As a credit analyst, I want residential stability scored, so that settled applicants are recognised in the score. | `credit_scoring/applicant.py::ApplicantManager::score_residential_stability` | 3 |
| US-06 | Meet Nayak (mkn12) | As a loan officer, I want to register a new applicant with all checks applied, so that only valid, unique applicants enter the system. | `credit_scoring/applicant.py::ApplicantManager::register_applicant` | 8 |
| US-13 | Kashish Nihlani (kdn5) | As a credit analyst, I want the length of credit history scored, so that thin files are treated with care. | `credit_scoring/credit_history.py::CreditHistoryScorer::score_credit_history_length` | 5 |
| US-14 | Kashish Nihlani (kdn5) | As a risk manager, I want recent hard searches penalised, so that credit-hungry behaviour lowers the score. | `credit_scoring/credit_history.py::CreditHistoryScorer::calculate_enquiry_penalty` | 3 |
| US-15 | Kashish Nihlani (kdn5) | As a risk manager, I want defaults and CCJs classified by severity, so that serious adverse history is handled correctly. | `credit_scoring/credit_history.py::CreditHistoryScorer::assess_default_record` | 5 |
| US-22 | Shivleela Kadamanchi (sk1188) | As an underwriter, I want the debt-to-income ratio calculated, so that over-indebted applicants are identified. | `credit_scoring/affordability.py::AffordabilityCalculator::calculate_debt_to_income_ratio` | 5 |
| US-23 | Shivleela Kadamanchi (sk1188) | As a credit analyst, I want the debt-to-income ratio converted into points, so that it feeds the overall score. | `credit_scoring/affordability.py::AffordabilityCalculator::score_debt_to_income` | 3 |
| US-24 | Shivleela Kadamanchi (sk1188) | As an underwriter, I want disposable income calculated after housing, debts and living costs, so that I know what the applicant can spare. | `credit_scoring/affordability.py::AffordabilityCalculator::calculate_disposable_income` | 5 |
| US-31 | Sai Deekshith Goud Chenagani (sdgc1) | As a loan officer, I want an automatic approve/refer/decline decision, so that simple cases are decided instantly. | `credit_scoring/decision.py::LendingDecisionEngine::make_lending_decision` | 5 |
| US-32 | Sai Deekshith Goud Chenagani (sdgc1) | As a loan officer, I want the maximum loan amount calculated, so that I can offer a smaller loan when the request is too high. | `credit_scoring/decision.py::LendingDecisionEngine::calculate_max_loan_amount` | 3 |
| US-33 | Sai Deekshith Goud Chenagani (sdgc1) | As a senior underwriter, I want to override automated decisions with a recorded reason, so that edge cases get human judgement under control. | `credit_scoring/decision.py::LendingDecisionEngine::apply_manual_override` | 5 |

## Sprint 3 - Decisions, persistence and reporting (2026-12-31 to 2027-01-01) - 52 points

| Id | Member | User story | Function (full path) | Points |
|---|---|---|---|---|
| US-07 | Meet Nayak (mkn12) | As a loan officer, I want applicant records saved to a text file, so that no data is lost when the tool closes. | `credit_scoring/applicant.py::ApplicantManager::save_applicants` | 3 |
| US-08 | Meet Nayak (mkn12) | As a loan officer, I want saved applicants loaded at start-up, with corrupted files detected, so that I can continue my work safely. | `credit_scoring/applicant.py::ApplicantManager::load_applicants` | 5 |
| US-09 | Meet Nayak (mkn12) | As a loan officer, I want to update an applicant's contact and residence details, so that records stay accurate. | `credit_scoring/applicant.py::ApplicantManager::update_applicant_details` | 5 |
| US-16 | Kashish Nihlani (kdn5) | As a risk manager, I want bankruptcy records checked, so that we never lend to undischarged bankrupts. | `credit_scoring/credit_history.py::CreditHistoryScorer::check_bankruptcy_status` | 2 |
| US-17 | Kashish Nihlani (kdn5) | As a credit analyst, I want the mix of credit types scored, so that experience with different credit products is recognised. | `credit_scoring/credit_history.py::CreditHistoryScorer::calculate_account_mix_score` | 3 |
| US-18 | Kashish Nihlani (kdn5) | As a credit analyst, I want all credit history factors combined into one score, so that the decision engine has a single history input. | `credit_scoring/credit_history.py::CreditHistoryScorer::calculate_credit_history_score` | 8 |
| US-25 | Shivleela Kadamanchi (sk1188) | As a risk manager, I want a stress buffer applied to disposable income, so that borrowers can cope with cost increases. | `credit_scoring/affordability.py::AffordabilityCalculator::calculate_max_affordable_payment` | 3 |
| US-26 | Shivleela Kadamanchi (sk1188) | As an applicant, I want to see the monthly repayment for my loan, so that I know what I am committing to. | `credit_scoring/affordability.py::AffordabilityCalculator::calculate_monthly_repayment` | 5 |
| US-27 | Shivleela Kadamanchi (sk1188) | As an underwriter, I want each loan classed as affordable, stretched or unaffordable, so that we lend responsibly (FCA affordability rules). | `credit_scoring/affordability.py::AffordabilityCalculator::assess_affordability` | 5 |
| US-34 | Sai Deekshith Goud Chenagani (sdgc1) | As an applicant, I want to know why I was declined, so that I can improve my credit profile. | `credit_scoring/decision.py::LendingDecisionEngine::generate_decline_reasons` | 3 |
| US-35 | Sai Deekshith Goud Chenagani (sdgc1) | As a loan officer, I want a plain-text credit report, so that I can share the outcome with the applicant. | `credit_scoring/decision.py::LendingDecisionEngine::format_credit_report` | 5 |
| US-36 | Sai Deekshith Goud Chenagani (sdgc1) | As a risk manager, I want portfolio statistics across assessments, so that I can monitor approval rates and score levels. | `credit_scoring/decision.py::LendingDecisionEngine::calculate_portfolio_statistics` | 5 |

## Sprint 4 - Integration and release (2027-01-02 to 2027-01-03) - team tasks

- T-04 Integration tests, symbolic trees, charts and test reports (final patch)
- T-05 Enter real tracking data and regenerate burndown, velocity and EVM
- T-06 Finish the report (Section A and B) and the CMMI evidence
- T-07 Record the video demonstration
- T-08 Tag v1.0.0, check the zip on a lab PC and submit

## Story points per member

| Member | Sprint 1 | Sprint 2 | Sprint 3 | Total |
|---|---|---|---|---|
| Meet Nayak (mkn12) | 13 | 13 | 13 | 39 |
| Kashish Nihlani (kdn5) | 13 | 13 | 13 | 39 |
| Shivleela Kadamanchi (sk1188) | 13 | 13 | 13 | 39 |
| Sai Deekshith Goud Chenagani (sdgc1) | 13 | 13 | 13 | 39 |
