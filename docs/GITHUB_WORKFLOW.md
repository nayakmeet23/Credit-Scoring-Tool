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

Done in Sprint 0 in a session of about two hours with all four members: every member picked a card (1, 2, 3, 5, 8, 13) without showing it, everyone revealed at once, the highest and lowest voters explained their reasoning, and the team voted again until the cards agreed. The votes were recorded round by round in `docs/planning_poker.md`. Afterwards the recorded rounds were replayed on point.poker to make one screenshot per round (`docs/planning_poker/`).

## 3. Working on a user story (every member, every story)

The function and its tests for each story were drafted with AI assistance before the sprints and kept as one patch per story. In each sprint the owner reviewed their story and applied it from their own GitHub account with `tools/apply_story.sh`:

```
git checkout main && git pull
bash tools/apply_story.sh US-01      # shows the owner and account, asks for confirmation
```

The script checks out the story's linked branch, applies the story patch, runs all of the owner's test packages (`python run_tests.py --member mkn12`), commits only if every test passes, pushes the branch and opens a **pull request** into `main` whose description contains `Closes #<issue number>`. A teammate then reviews the changes, approves the pull request and merges it with **Create a merge commit**. **The branch is not deleted.** The board workflows move the card to *In review* and *Done*.

Only commit your own module and your own `<user_id>/` folder. The commit author must be you, so each member's work shows under their own GitHub account.

## 4. Configuration management strategy

| Practice | How we apply it |
|---|---|
| Configuration items | Source modules, test packages, `project_management/` data, `docs/`, README, report |
| Identification | One branch per user story (`US-xx-name`), commit messages start with the story id |
| Baselines | `main` after each sprint, tagged `sprint-1`, `sprint-2`, `sprint-3`; the submission is tagged `v1.0.0` |
| Change control | Pull request + one reviewer approval; `main` is protected |
| Status accounting | GitHub Project board (status, owner, dates) and the issue history |
| Audits | Sprint review checklist: tests pass, coverage reported, board up to date (see CMMI evidence) |
| Versioning | Semantic versioning for releases: `v0.1.0` backbone, `v1.0.0` submission; sprint baselines are named `sprint-N` |

Tag a baseline at the end of each sprint:

```
git checkout main && git pull
git tag -a sprint-1 -m "Sprint 1 baseline (US-01..03, 10..12, 19..21, 28..30)"
git push origin sprint-1
```
