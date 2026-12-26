# GitHub workflow and configuration management

Repository: https://github.com/nayakmeet23/Credit-Scoring-Tool

## Sprints

| Sprint | Dates | Content |
|---|---|---|
| 0 - Setup and backbone | 26 Dec 2026 | Planning Poker, repository, board, backbone (T-01 to T-03) |
| 1 - Inputs and validation | 27-28 Dec 2026 | US-01-03, 10-12, 19-21, 28-30 |
| 2 - Core scoring factors | 29-30 Dec 2026 | US-04-06, 13-15, 22-24, 31-33 |
| 3 - Decisions, persistence and reporting | 31 Dec 2026 - 1 Jan 2027 | US-07-09, 16-18, 25-27, 34-36 |
| 4 - Integration and release | 2-3 Jan 2027 | final patch, tracking data, report, video, v1.0.0 (T-04 to T-08) |

At the end of each sprint: close its milestone, move its cards to Done and tag the baseline (`sprint-1`, `sprint-2`, `sprint-3`, then `v1.0.0`).

## 1. One-off set-up (Meet, Sprint 0)

1. **Access.** Under Settings > Collaborators, add Kashish, Shivleela and Deekshith Sai, plus the professor's and every TA's GitHub id (the brief requires this).
2. **Backbone commit.** Commit the backbone (empty functions, test helpers, text menu, documentation scaffolding) on `main` and push it.
3. **Issues, sprints and branches.** With the GitHub CLI installed and logged in (`gh auth login`), run this from the repository folder:
   ```
   bash docs/create_github_issues.sh
   ```
   It creates the labels, a milestone for each of the 5 sprints, one issue per user story (US-01 to US-36), one issue per team task (T-01 to T-08) and one branch per story (`US-01-validate-applicant-age`, ...). Without the CLI, create them by hand from `docs/github_issues.csv`.
4. **Board.** Create a GitHub Project (Projects > New project > Board) with the columns *Backlog, Sprint backlog, In progress, In review, Done*. Add the custom fields *Sprint*, *Story points*, *Start date* and *End date*, then add all 44 issues (36 stories + 8 tasks). Assign each story to its owner and share the tasks out.
5. **Link branches.** Open each issue and use **Development > Link a branch** to link its story branch. The brief requires every story to have a linked branch.
6. **Protect main.** Under Settings > Branches > Add rule for `main`: require a pull request with 1 approval before merging.

## 2. Planning Poker (evidence for the report and video)

Done in Sprint 0 on point.poker: every member picked a card (1, 2, 3, 5, 8, 13) without showing it, everyone revealed at once, the highest and lowest voters explained their reasoning, and the team voted again until the cards agreed. The round-by-round record is `docs/planning_poker.md` and the screenshot of every round is in `docs/planning_poker/`.

## 3. Working on a user story (every member, every story)

```
git checkout main
git pull
git checkout US-01-validate-applicant-age        # the branch linked to your issue
#   implement the function + write the tests for all 11 techniques
python run_tests.py --member mkn12               # everything must pass
git add credit_scoring/applicant.py mkn12/
git commit -m "US-01: validate applicant age + tests (EP, BVA, CP, random, WB, symbolic, concolic)"
git push -u origin US-01-validate-applicant-age
```

Then open a **pull request** into `main` whose description contains `Closes #<issue number>`. A teammate reviews it (code review evidence), approves it and merges with **Create a merge commit**. **Do not delete the branch.** Move the card to *Done* and set its end date.

Only commit your own module and your own `<user_id>/` folder. The commit author must be you, so each member's work shows under their own GitHub account.

## 4. Configuration management strategy

| Practice | How we apply it |
|---|---|
| Configuration items | Source modules, test packages, `project_management/` data, `docs/`, README, report |
| Identification | One branch per user story (`US-xx-name`), commit messages start with the story id |
| Baselines | `main` after each sprint review, tagged `sprint-1`, `sprint-2`, `sprint-3`, `v1.0-submission` |
| Change control | Pull request + one reviewer approval; `main` is protected |
| Status accounting | GitHub Project board (status, owner, dates) and the issue history |
| Audits | Sprint review checklist: tests pass, coverage reported, board up to date (see CMMI evidence) |
| Versioning | Semantic versioning of the tags: v0.1.0 backbone, v0.2.0, v0.3.0, v0.4.0 per sprint, v1.0.0 submission |

Tag a baseline at the end of each sprint:

```
git checkout main && git pull
git tag -a sprint-1 -m "Sprint 1 baseline (US-01..03, 10..12, 19..21, 28..30)"
git push origin sprint-1
```
