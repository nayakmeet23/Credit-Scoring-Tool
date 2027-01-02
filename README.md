# Credit Scoring Tool

CO7095 Software Measurement and Quality Assurance, group assignment 2026-27.

The Credit Scoring Tool is a back-end application with a simple text menu. It registers loan applicants and scores their credit history, affordability and stability on a 0-999 scale. From that it assigns a risk band, prices the loan, makes an approve / refer / decline decision and produces a plain-text credit report. Data is stored in a serialized JSON text file, so no database is needed.

| Member | User id | Module (user stories) |
|---|---|---|
| Meet Nayak | mkn12 | `credit_scoring/applicant.py` -> class `ApplicantManager` (US-01 to US-09) |
| Kashish Nihlani | kdn5 | `credit_scoring/credit_history.py` -> class `CreditHistoryScorer` (US-10 to US-18) |
| Shivleela Kadamanchi | sk1188 | `credit_scoring/affordability.py` -> class `AffordabilityCalculator` (US-19 to US-27) |
| Sai Deekshith Goud Chenagani | sdgc1 | `credit_scoring/decision.py` -> class `LendingDecisionEngine` (US-28 to US-36) |

Each user story is one static method of the member's class, so every piece of code has a "file -> class -> function" path, e.g. `credit_scoring/applicant.py -> ApplicantManager -> validate_applicant_age`.

`credit_scoring/service.py`, `cli.py` and `main.py` are the shared backbone (Sprint 0).

---

## 1. Requirements

- **Python 3.8 or newer** (tested on 3.10 and 3.13). Only the standard library is used by the application.
- **coverage.py** to measure test coverage: `python -m pip install coverage`
- **z3-solver** (optional): the symbolic execution tests ask the z3 SMT solver to re-check every path condition (Lecture 11). Without it that one check is skipped and everything else still runs: `python -m pip install z3-solver`
- PyCharm (Community or Professional).

Optional, only needed to regenerate generated files (not needed to run the code or the tests):
- **TSLgenerator** (Lab 8) to regenerate the category partition test frames
- **Pynguin** (Labs 9 and 10, needs Python 3.10) to regenerate the random and mutation test files
- `matplotlib` for the burndown and velocity charts
- Graphviz (`dot`) for the symbolic execution trees and the PERT diagram

## 2. Uncompress and open in PyCharm (Percy Gee lab)

1. Copy `Credit-Scoring-Tool.zip` to your drive (e.g. `H:\`), right-click it, choose **Extract All...** and extract.
2. Start PyCharm and choose **File > Open...**. Select the extracted `Credit-Scoring-Tool` folder (the folder that contains `main.py`) and click **OK** / **Trust Project**.
3. Set the interpreter: **File > Settings > Project: Credit-Scoring-Tool > Python Interpreter**. Pick the lab's Python 3 interpreter, or click **Add Interpreter > Virtualenv** to create a new environment.
4. Install coverage.py: open the PyCharm **Terminal** tab (bottom of the window) and run:
   ```
   python -m pip install -r requirements.txt
   ```
   If the lab blocks installing packages, everything still runs. Use PyCharm Professional's **Run with Coverage** button instead, or skip coverage.
5. Make sure the project folder is the working directory. It is by default. If PyCharm asks, mark the project folder as **Sources Root** (right-click the folder > **Mark Directory as > Sources Root**).

## 3. Compile and run the application

Python is compiled to bytecode automatically when it runs. To check that every file compiles without running anything:

```
python -m compileall credit_scoring
```

Run the text menu, either by right-clicking `main.py` and choosing **Run 'main'**, or from the terminal:

```
python main.py
```

The menu loads `data/applicants.json`, which holds four sample applicants:

| Id | Applicant | Try a loan of | Expected decision |
|---|---|---|---|
| SHAPR-0001 | Priya Sharma | 10000 over 48 months | APPROVE |
| WALJA-0002 | James Walker | 6000 over 36 months | REFER |
| KHAAI-0003 | Aisha Khan | 15000 over 60 months | DECLINE |
| LIXTO-0004 | Tom Li | 2000 over 24 months | APPROVE |

Menu options: 1 register, 2 list, 3 assess, 4 update details, 5 underwriter override, 6 portfolio statistics, 7 save and exit. To reset the data, copy `data/sample_applicants.json` over `data/applicants.json`.

## 4. Run the tests

Every member has one test package per technique, named `<user_id>.test.<blackbox|whitebox>.<technique>`:

| Black-box | White-box | Research component (white-box) |
|---|---|---|
| `equivalence_partitioning` | `statement_testing` | `symbolic_execution` (+ z3) |
| `boundary_value_analysis` | `branch_testing` | `concolic_testing` |
| `category_partition` (TSLgenerator) | `condition_testing` (truth tables) | |
| `random_testing` (+ Pynguin RANDOM) | `loop_testing` | |
| | `mutation_testing` (+ Pynguin MUTATION_ANALYSIS) | |

### 4.1 All packages with coverage (one command)

```
python run_tests.py
```

This runs each of the 44 packages separately with `coverage run --branch`, limited to that member's module. It prints the number of tests, the pass/fail result and the statement, branch and total coverage. The results are also saved to `reports/test_results.md`. Useful options:

```
python run_tests.py --member mkn12                 # one member
python run_tests.py --technique symbolic_execution # one technique for everyone
python run_tests.py --html                         # HTML coverage reports in reports/html/
python run_tests.py --verbose                      # show every test name
```

**Expected failures.** 2,005 of the 4,011 tests generated by Pynguin are marked `@unittest.expectedFailure`. In each of them Pynguin passed a value of the wrong type (for example a list where a number is expected), the call raised a `TypeError` (1,841 tests) or an `AttributeError` (164), and Pynguin marked the test `xfail(strict=True)`. The functions document their argument types and do not check them; invalid values of the right type raise `ValueError` and are tested normally. `tools/pynguin_to_unittest.py` turns that marker into `@unittest.expectedFailure`. Such a test passes only while the call still raises, so with `-v` unittest lists it as "expected failure" and counts it as passed. The 2,474 test cases we designed are all ordinary tests.

### 4.2 One package from the terminal

```
python -m unittest discover -s mkn12/test/blackbox/category_partition -t . -v
python -m coverage run --branch --include=credit_scoring/applicant.py -m unittest discover -s mkn12/test/blackbox/category_partition -t .
python -m coverage report -m
```

Replace the member id, the technique and the module (see the table at the top).

### 4.3 One package in PyCharm

Right-click a technique folder, e.g. `kdn5/test/whitebox/branch_testing`, and choose **Run 'Python tests in branch_testing'**. For coverage, choose **More Run/Debug > Run 'Python tests in ...' with Coverage**. Every test case appears separately in the Run window.

### 4.4 Integration tests (backbone)

```
python -m unittest discover -s integration_tests -t . -v
```

29 tests: 9 end-to-end tests of the service layer and the text menu (`test_service_and_cli.py`) and 20 regression tests for the defects fixed in Sprint 4 (`test_bug_fixes.py`).

## 5. Project layout

```
credit_scoring/        application code (4 member modules + service + text menu)
mkn12/ kdn5/ sk1188/ sdgc1/
    test/blackbox/<technique>/    black-box test packages
    test/whitebox/<technique>/    white-box, symbolic execution and concolic packages
test_support/          shared helpers: table-driven cases, TSL frames, truth tables, loop
                       pass counter, symbolic paths (+ z3), concolic tracer
integration_tests/     end-to-end tests of the backbone
data/                  applicants.json (working data) and sample_applicants.json
project_management/    user stories, tracking data, measurement.py (PERT, COCOMO, EVM)
docs/                  symbolic execution trees, charts, CMMI evidence, GitHub workflow
tools/                 symbolic trees, mutation analysis, Pynguin converter, test case index
run_tests.py           runs every test package with coverage
main.py                starts the text menu
```

## 6. Tools from the labs and how to re-run them

### 6.1 Category partition with TSLgenerator (Lab 8)

Each user story has a TSL specification in `<member>/test/blackbox/category_partition/tsl/US-xx_<function>.txt` and the frames TSLgenerator produced in the matching `.tsl` file. Every frame is one test case; a test fails if a frame has no test. To regenerate the frames (Linux binary from https://github.com/alexorso/tslgenerator):

```
TSLgenerator-linux -s kdn5/test/blackbox/category_partition/tsl/US-11_calculate_credit_utilisation.txt
TSLgenerator-linux kdn5/test/blackbox/category_partition/tsl/US-11_calculate_credit_utilisation.txt -o kdn5/test/blackbox/category_partition/tsl/US-11_calculate_credit_utilisation.tsl
```

### 6.2 Random and mutation tests with Pynguin (Labs 9 and 10)

`random_testing/test_pynguin_random.py` and `mutation_testing/test_pynguin_mutation.py` were generated by Pynguin and converted to unittest by `tools/pynguin_to_unittest.py`. To regenerate (Python 3.10 virtual environment):

```
python3.10 -m venv .venv && . .venv/bin/activate && pip install pynguin
export PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0
pynguin --project-path . --output-path pynguin-results --module-name credit_scoring.credit_history \
        --algorithm RANDOM --assertion_generation NONE --seed 0 --maximum-search-time 30 \
        --create-coverage-report True --coverage-metrics BRANCH                       # random testing
pynguin --project-path . --output-path pynguin-results --module-name credit_scoring.credit_history \
        --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS --seed 0 \
        --maximum-search-time 10 --maximum-mutation-time 180                          # mutation testing
python tools/pynguin_to_unittest.py pynguin-results/test_credit_history.py kdn5 random
```

Run Pynguin in a copy of the project: it really calls the code, and `save_applicants` writes files.

### 6.3 Mutation analysis of our own tests (Lecture 10)

```
python tools/mutation_analysis.py                       # all members -> reports/mutation_analysis.md
python tools/mutation_analysis.py --member sk1188
python tools/mutation_analysis.py --exclude-package mutation_testing   # score before the mutant-killing tests
```

Equivalent mutants (checked by hand, with the reason) are listed in `tools/equivalent_mutants/<member>.json`.

### 6.4 Documentation

```
python tools/render_symbolic_trees.py         # docs/symbolic_trees/<member>/*.png + path_conditions.md (with z3 result)
python tools/test_case_index.py               # docs/test_case_index.md (every test case per user story)
python tools/test_results_by_function.py      # docs/test_results_by_function.md (expected and actual value and result of every test case)
python project_management/measurement.py      # PERT, COCOMO I/II, EVM, burndown, velocity
```

## 7. GitHub

Repository: https://github.com/nayakmeet23/Credit-Scoring-Tool

Each user story is a GitHub issue on the GitHub Project board with its own branch (`US-xx-short-name`). Branches are kept after merging as evidence. See `docs/GITHUB_WORKFLOW.md`.
