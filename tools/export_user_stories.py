"""Export the user stories for the report and for GitHub.

Reads project_management/user_stories.json and writes:
  docs/user_stories.md         - table for the report (who, which function, points)
  docs/github_issues.csv       - one row per issue (title, body, labels, milestone)
  docs/create_github_issues.sh - GitHub CLI script that creates the labels,
                                 milestones (sprints), issues and story branches

Usage:  python tools/export_user_stories.py
"""

import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def slug(function_path):
    return function_path.split("::")[-1].replace("_", "-")


def main():
    with open(os.path.join(ROOT, "project_management", "user_stories.json"), encoding="utf-8") as h:
        data = json.load(h)
    members, sprints, stories = data["members"], data["sprints"], data["stories"]

    lines = ["# User stories\n",
             "36 fixed-size user stories, 9 per member, 3 per member per sprint. Story points were "
             "estimated with Planning Poker (Fibonacci deck 1, 2, 3, 5, 8, 13).\n"]
    for number in sorted(sprints, key=int):
        sprint = sprints[number]
        tasks = [t for t in data.get("tasks", []) if str(t["sprint"]) == number]
        if tasks:
            lines.append("\n## {} ({} to {}) - team tasks\n".format(
                sprint["name"], sprint["start"], sprint["end"]))
            lines.extend("- {} {}".format(t["id"], t["title"]) for t in tasks)
            continue
        total = sum(s["points"] for s in stories if str(s["sprint"]) == number)
        lines.append("\n## {} ({} to {}) - {} points\n".format(
            sprint["name"], sprint["start"], sprint["end"], total))
        lines.append("| Id | Member | User story | Function (full path) | Points |")
        lines.append("|---|---|---|---|---|")
        for story in stories:
            if str(story["sprint"]) == number:
                lines.append("| {} | {} ({}) | {} | `{}` | {} |".format(
                    story["id"], members[story["member"]], story["member"], story["story"],
                    story["function"], story["points"]))
    lines.append("\n## Story points per member\n")
    lines.append("| Member | Sprint 1 | Sprint 2 | Sprint 3 | Total |")
    lines.append("|---|---|---|---|---|")
    for user_id, name in members.items():
        per = [sum(s["points"] for s in stories if s["member"] == user_id and s["sprint"] == n)
               for n in (1, 2, 3)]
        lines.append("| {} ({}) | {} | {} | {} | {} |".format(name, user_id, *per, sum(per)))
    with open(os.path.join(ROOT, "docs", "user_stories.md"), "w", encoding="utf-8") as h:
        h.write("\n".join(lines) + "\n")

    with open(os.path.join(ROOT, "docs", "github_issues.csv"), "w", newline="",
              encoding="utf-8") as h:
        writer = csv.writer(h)
        writer.writerow(["title", "body", "labels", "milestone", "assignee_user_id", "branch"])
        for story in stories:
            writer.writerow([
                "{} {}".format(story["id"], story["story"].split(",")[1].strip().capitalize()),
                "{}\n\nFunction: `{}`\nStory points: {}\nTests: all 11 technique packages "
                "under `{}/test/`".format(story["story"], story["function"], story["points"],
                                          story["member"]),
                "user-story,{},{}-points".format(story["member"], story["points"]),
                sprints[str(story["sprint"])]["name"], story["member"],
                "{}-{}".format(story["id"], slug(story["function"]))])

    script = ["#!/usr/bin/env bash",
              "# Creates labels, sprint milestones, one issue per user story and one branch per",
              "# story in the GitHub repository. Needs the GitHub CLI (gh auth login) and must be",
              "# run inside the cloned repository. Run it ONCE.",
              "set -e",
              "REPO=nayakmeet23/Credit-Scoring-Tool", ""]
    for label, colour in [("user-story", "0e8a16"), ("mkn12", "1d76db"), ("kdn5", "5319e7"),
                          ("sk1188", "fbca04"), ("sdgc1", "d93f0b")] + \
            [("{}-points".format(p), "c5def5") for p in (2, 3, 5, 8)]:
        script.append('gh label create "{}" --color {} --repo "$REPO" --force'.format(label, colour))
    script.append("")
    script.append('gh label create "task" --color bfd4f2 --repo "$REPO" --force')
    script.append("")
    for number in sorted(sprints, key=int):
        sprint = sprints[number]
        script.append('gh api "repos/$REPO/milestones" -f title="{}" -f due_on="{}T17:00:00Z" '
                      '|| true'.format(sprint["name"], sprint["end"]))
    script.append("")
    script.append("git fetch origin")
    for story in stories:
        title = "{} {}".format(story["id"], story["story"].split(",")[1].strip().capitalize())
        body = "{}\\n\\nFunction: \\`{}\\`\\nStory points: {}".format(
            story["story"], story["function"], story["points"])
        script.append('gh issue create --repo "$REPO" --title "{}" --body "$(printf "{}")" '
                      '--label "user-story,{},{}-points" --milestone "{}"'.format(
                          title.replace('"', "'"), body.replace('"', "'"), story["member"],
                          story["points"], sprints[str(story["sprint"])]["name"]))
        branch = "{}-{}".format(story["id"], slug(story["function"]))
        script.append('git push origin "origin/main:refs/heads/{}" || true'.format(branch))
    for task in data.get("tasks", []):
        script.append('gh issue create --repo "$REPO" --title "{} {}" --body "Team task for {}." '
                      '--label "task" --milestone "{}"'.format(
                          task["id"], task["title"], sprints[str(task["sprint"])]["name"],
                          sprints[str(task["sprint"])]["name"]))
    script.append('echo "Done. Now link each issue to its branch (Development > Link a branch) '
                  'and add the issues to the GitHub Project board."')
    path = os.path.join(ROOT, "docs", "create_github_issues.sh")
    with open(path, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(script) + "\n")
    print("Wrote docs/user_stories.md, docs/github_issues.csv and docs/create_github_issues.sh")


if __name__ == "__main__":
    main()
