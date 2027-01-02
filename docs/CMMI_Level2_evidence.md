# CMMI Level 2 (Managed) - documentation audit

CMMI-DEV Maturity Level 2 has seven process areas. For each one this file lists what we did and where the evidence is. GitHub evidence is in the report, Appendix D (Figures 11-22).

## 1. Requirements Management (REQM)

| Practice | Evidence |
|---|---|
| Understand requirements | 36 user stories in "As a... I want... so that..." form, with acceptance rules in each function's docstring (`project_management/user_stories.json`, `docs/user_stories.md`) |
| Obtain commitment | All four members estimated the stories in a Planning Poker session in Sprint 0 (`docs/planning_poker.md`, 53 rounds); every member has 39 points |
| Manage changes | One GitHub issue per story and per task; every change reached `main` through a pull request (Figures 15, 16, 22) |
| Bidirectional traceability | Story -> issue -> linked branch -> pull request ("Closes #N") -> function -> 11 test packages. Each test file names its story (e.g. "US-06"); `docs/test_case_index.md` lists every test case of every story |
| Identify inconsistencies | Code review found 13 defects where modules connect or rules were missing (section 6); they were logged as issues and fixed or recorded as known defects |

## 2. Project Planning (PP)

| Practice | Evidence |
|---|---|
| Estimate scope (WBS) | Backbone (T-01 to T-03), 36 stories over Sprints 1-3, integration and release tasks T-04 to T-08 (`docs/user_stories.md`) |
| Estimate size and effort | Story points (Planning Poker); SLOC, COCOMO I and II (`project_management/measurement_results.md`) |
| Schedule | PERT network, critical path and probability of meeting the deadline (`docs/charts/pert_network.png`); sprint dates on the board and milestones (Figures 13, 14, 17) |
| Budget | EVM budget at completion: 15 h per member per sprint x 4 members x 3 sprints = 180 h x GBP 15 = GBP 2,700 |
| Risks | Risk log below |
| Resources and skills | One module per member (README, report Section B) |
| Commitment to plan | Sprint milestones with due dates (Figure 17); each sprint's stories moved into Sprint backlog at its start (Figure 21) |

### Risk log

Written up on 2 January 2027 from the risks the team identified and met during the project.

| Risk | Effect | Response |
|---|---|---|
| Short time to the deadline (re-planned on 25 Dec) | PERT gives 45.6% probability of finishing within 10 days | Two-day sprints; stories estimated so each member has 13 points per sprint |
| Team away over Christmas and New Year | Fewer working days | Sessions in the evenings; Sprint 3 done in one session on 31 Dec |
| One shared laptop for committing | Commit under the wrong GitHub account | Helper script shows the account and asks for confirmation; spare account logged out (28 and 30 Dec) |
| Tool versions (Pynguin needs Python 3.10, lab PC setup) | Tests or tools not running on the lab PC | Tests use only the standard library plus coverage.py and z3; Pynguin output is committed as normal unittest files |
| Story branches depending on each other | A story patch does not apply | Rule agreed on 28 Dec: merge each story before running the owner's next one |

## 3. Project Monitoring and Control (PMC)

| Practice | Evidence |
|---|---|
| Monitor progress | Burndown chart per sprint and velocity chart (`docs/charts/`), from `project_management/tracking_data.json` |
| Monitor cost and schedule | EVM per sprint: PV, EV, AC, SV, CV, SPI, CPI, EAC (`measurement_results.md`) |
| Monitor commitments and risks | Board status (Figures 11, 21); session log below; written stand-up at the start of the 31 Dec session |
| Take corrective action | Actions in the session log below and the defect fixes in section 6 |

### Session log

Sprints 1 and 2: each working session began with the team agreeing the order of stories and reviewers (no written notes were kept). Sprint 3: stand-up recorded at the start of the session.

| Date | Session | Done | Issues raised and action taken |
|---|---|---|---|
| 27 Dec | 14:38-15:21 | US-01 (#45), US-10 (#46), US-19 (#47), US-28 (#48); 16 points, 36 left | Helper script failed on macOS bash 3.2: a fixed copy was used. Two members' commits showed usernames: asked to set their profile names |
| 28 Dec | 23:34-00:00 | US-29, 30, 20, 21, 11, 12, 02, 03 (#49-#56); 36 points, Sprint 1 complete | US-30 and US-21 did not apply until the owner's previous story was merged: agreed to merge each story before the next. A commit was made under the wrong account and redone |
| 29 Dec | 22:41-23:14 | US-04 (#57), US-22 (#58), US-31 (#59), US-13 (#60); 17 points, 35 left | Merging shared between all four members |
| 30 Dec | 21:54-22:27 | US-14, 15, 32, 33, 23, 24, 05, 06 (#61-#68); 35 points, Sprint 2 complete | - |
| 31 Dec | about 18:05-19:29 | US-25-27, 34-36, 07-09, 16-18 (#69-#80); 52 points, Sprint 3 complete | Stand-up: team away on 1 Jan, so Sprint 3 done in one session; Meet leaving at 20:00. Reviewers approved and merged each other's pull requests; 9 of the 12 (#72-#80) carry a review comment |

The sessions above are the joint sessions in which the stories were applied, reviewed and merged on one laptop. The hours in `project_management/tracking_data.json` (28 h, 29.5 h and 12 h for Sprints 1-3) were reported by each member at the end of the sprint. They also include each member's own time outside these sessions: reading and checking the code, running the tests, reviewing teammates' pull requests and working on the report.

## 4. Supplier Agreement Management (SAM)

The project has no paid suppliers or subcontractors. It does depend on third-party tools and services, which we selected, listed with their minimum versions in `requirements.txt` and accepted by testing:

| Supplier / component | Used for | Selection and acceptance |
|---|---|---|
| GitHub (repository, Projects, pull requests) | Version control, board, reviews | Required by the brief; access granted to the module staff |
| coverage.py | Statement and branch coverage | Taught in the labs; minimum version (`coverage>=5.0`) in `requirements.txt`; results checked against hand counts on small functions |
| z3-solver | Checking path conditions in symbolic execution | Open source SMT solver; optional (`test_support` works without it); results compared with the hand-derived path conditions |
| Pynguin | Generated random and mutation-analysis tests | Taught in the labs; runs on Python 3.10; output committed as plain unittest files and reviewed |
| TSLgenerator | Category-partition test frames | Taught in the labs; TSL specifications and frames committed per story |
| point.poker | Displaying Planning Poker rounds | Free web tool; used to reproduce the recorded votes as screenshots |
| Claude (AI assistant) | Drafting code, tests and documents, reviewing the code | Permitted by the module convener; every member reviewed and applied their own stories, and all output was checked by the test suites |

## 5. Measurement and Analysis (MA)

| Practice | Evidence |
|---|---|
| Measurement objectives | Quality: test pass rate, coverage per technique, mutation score. Process: velocity, schedule and cost performance |
| Specify measures | Statement, branch and total coverage (coverage.py); tests passed/failed; story points; SPI/CPI; cyclomatic complexity V(G) of each function |
| Collect and store data | `reports/test_results.md` and `.json` (from `run_tests.py`), `project_management/tracking_data.json` |
| Analyse and communicate | Report sections on testing and measurement |

## 6. Process and Product Quality Assurance (PPQA)

| Practice | Evidence |
|---|---|
| Objectively evaluate processes | `main` is protected: every merge needs a pull request with one approval from another member (Figure 19); no member approved their own pull request |
| Objectively evaluate work products | Definition of Done: function implemented, all 11 technique packages passing, docstring present, reviewed by a teammate. `tools/apply_story.sh` runs the owner's test packages and does not commit if any test fails |
| Communicate non-compliance | Review comments on pull requests #72-#80 (Sprint 3); a code review on 27-31 Dec found 13 defects, logged as GitHub issues with the `bug` label |
| Keep records | Pull request reviews; `reports/test_results.md`; `integration_tests/test_bug_fixes.py` (one regression test per fixed defect) |

Defects from the code review: 12 were fixed in one pull request with 19 regression tests (each fails on the code before the fix) plus one control test. Ten were in the shared `service.py` and `cli.py`; two (US-06 registration accepting an invalid residential status or negative years, US-09 update accepting an e-mail already used by another applicant) are now checked in the menu before the story function is called, so the agreed story functions and their tests are unchanged. One is recorded as a known defect: US-04 `generate_applicant_id` accepts names made only of spaces, which cannot happen in the application because the menu strips each answer, so a name of spaces arrives empty and is rejected. A suspected US-28 defect (history score of exactly 20 not capped) was checked and is not a defect: the specification caps scores under 20.

## 7. Configuration Management (CM)

| Practice | Evidence |
|---|---|
| Identify configuration items | See `docs/GITHUB_WORKFLOW.md`, section 4 |
| Change and release control | Branch per story, protected `main`, pull request approval (Figures 18, 19, 22) |
| Baselines | Git tags `v0.1.0` (backbone), `sprint-1`, `sprint-2`, `sprint-3`, `v1.0.0` (submission) |
| Configuration status accounting | GitHub Project board and commit history (Figures 11-13, 21) |
| Configuration audits | Sprint-end audit below |

### Sprint-end audit

| Check | Sprint 1 | Sprint 2 | Sprint 3 |
|---|---|---|---|
| All stories merged into `main`, branches still present | Yes | Yes | Yes |
| Owner's test packages passed before each commit (helper script) | Yes | Yes | Yes |
| Board cards show owner, sprint, start and end date | Yes (cards moved to Done on 31 Dec) | Yes (cards moved to Done on 31 Dec) | Yes (moved by board workflows) |
| Burndown data recorded | Sprint log; `tracking_data.json` in Sprint 4 | Sprint log; `tracking_data.json` in Sprint 4 | Sprint log; `tracking_data.json` in Sprint 4 |
| Baseline tag pushed and milestone closed | `sprint-1` | `sprint-2` | `sprint-3` |
