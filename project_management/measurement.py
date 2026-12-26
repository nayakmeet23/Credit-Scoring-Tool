"""Software development measurement for the Credit Scoring Tool.

Computes and documents:
  1. PERT network: expected times, variances, forward/backward pass,
     slack, critical path and the probability of meeting the deadline.
  2. COCOMO I (basic + intermediate) from the measured size of the code.
  3. COCOMO II (post-architecture model) with scale factors and
     effort multipliers.
  4. Earned Value Management per sprint (PV, EV, AC, SV, CV, SPI, CPI,
     EAC, ETC, VAC) from project_management/tracking_data.json.
  5. Burndown chart per sprint and a velocity chart.

Usage:  python project_management/measurement.py
Output: project_management/measurement_results.md and charts in docs/charts/
        (charts need matplotlib; the PERT diagram needs Graphviz "dot").
"""

import io
import json
import math
import os
import shutil
import subprocess
import tokenize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHARTS = os.path.join(ROOT, "docs", "charts")

# ---------------------------------------------------------------------------
# 1. PERT - durations in working days (optimistic, most likely, pessimistic)
# ---------------------------------------------------------------------------
ACTIVITIES = [
    # id, description, o, m, p, predecessors - re-planned on 26 Dec 2026 for the
    # remaining time before the deadline (sprints of two days)
    ("A", "Project set-up: repo, GitHub Project board, PyCharm", 0.25, 0.5, 1, []),
    ("B", "User stories and Planning Poker", 0.5, 1, 1.5, ["A"]),
    ("C", "Backbone: empty classes and functions", 0.25, 0.5, 1, ["B"]),
    ("D", "Sprint 1: code + all test techniques", 1.5, 2, 2.5, ["C"]),
    ("E", "Sprint 2: code + all test techniques", 1.5, 2, 2.5, ["D"]),
    ("F", "Sprint 3: code + all test techniques", 1.5, 2, 2.5, ["E"]),
    ("G", "Symbolic execution and concolic research", 1, 2, 3, ["C"]),
    ("H", "Project measurement (PERT, COCOMO, EVM)", 0.5, 1, 2, ["B"]),
    ("I", "CMMI Level 2 documentation audit", 0.5, 1, 1.5, ["B"]),
    ("J", "Integration testing and coverage", 0.25, 0.5, 1, ["F"]),
    ("K", "README and lab PC import check", 0.25, 0.5, 1, ["J"]),
    ("L", "Report writing", 0.5, 1, 2.5, ["F", "G", "H", "I"]),
    ("M", "Video demonstration", 0.25, 0.5, 1, ["K", "L"]),
    ("N", "Final review and submission", 0.1, 0.25, 0.5, ["M"]),
]
SHORT_NAMES = {"A": "Set-up", "B": "User stories", "C": "Backbone", "D": "Sprint 1",
               "E": "Sprint 2", "F": "Sprint 3", "G": "Symbolic research", "H": "Measurement",
               "I": "CMMI audit", "J": "Integration tests", "K": "README / lab check",
               "L": "Report", "M": "Video", "N": "Submit"}
PROJECT_START = "2026-12-25"
DEADLINE_DAYS = 10  # 25 Dec 2026 -> 4 Jan 2027, 5 pm


def pert():
    table = {}
    for ident, text, o, m, p, preds in ACTIVITIES:
        te = (o + 4 * m + p) / 6.0
        table[ident] = {"text": text, "o": o, "m": m, "p": p, "preds": preds,
                        "te": te, "var": ((p - o) / 6.0) ** 2}
    order = [a[0] for a in ACTIVITIES]
    for ident in order:  # forward pass (activities are listed in dependency order)
        node = table[ident]
        node["es"] = max([table[p]["ef"] for p in node["preds"]] or [0.0])
        node["ef"] = node["es"] + node["te"]
    finish = max(node["ef"] for node in table.values())
    for ident in reversed(order):  # backward pass
        node = table[ident]
        successors = [s for s in order if ident in table[s]["preds"]]
        node["lf"] = min([table[s]["ls"] for s in successors] or [finish])
        node["ls"] = max(0.0, node["lf"] - node["te"])
        node["slack"] = abs(round(node["ls"] - node["es"], 6))
    critical = [ident for ident in order if abs(table[ident]["slack"]) < 1e-9]
    variance = sum(table[i]["var"] for i in critical)
    z = (DEADLINE_DAYS - finish) / math.sqrt(variance)
    probability = 0.5 * (1 + math.erf(z / math.sqrt(2)))
    return table, critical, finish, variance, z, probability


def pert_diagram(table, critical):
    if shutil.which("dot") is None:
        return None
    lines = ["digraph PERT {", "  rankdir=TB; nodesep=0.3; ranksep=0.35;", '  node [shape=record, fontname="Helvetica", fontsize=10];',
             '  Start [shape=circle, label="Start"]; End [shape=doublecircle, label="End"];']
    for ident, node in table.items():
        colour = ', color="#c0392b", penwidth=2' if ident in critical else ""
        lines.append('  {} [label="{{ES {:.2f}|TE {:.2f}|EF {:.2f}}}|{}: {}|'
                     '{{LS {:.2f}|Slack {:.2f}|LF {:.2f}}}"{}];'.format(
                         ident, node["es"], node["te"], node["ef"], ident, SHORT_NAMES[ident],
                         node["ls"], node["slack"], node["lf"], colour))
    for ident, node in table.items():
        sources = node["preds"] or ["Start"]
        for source in sources:
            crit = source in critical + ["Start"] and ident in critical
            lines.append("  {} -> {}{};".format(source, ident,
                                                ' [color="#c0392b", penwidth=2]' if crit else ""))
    for ident in table:
        if not any(ident in other["preds"] for other in table.values()):
            lines.append('  {} -> End [color="#c0392b", penwidth=2];'.format(ident))
    lines.append("}")
    os.makedirs(CHARTS, exist_ok=True)
    dot_file = os.path.join(CHARTS, "pert_network.dot")
    with open(dot_file, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    png = os.path.join(CHARTS, "pert_network.png")
    subprocess.run(["dot", "-Tpng", "-Gdpi=120", dot_file, "-o", png], check=True)
    return png


# ---------------------------------------------------------------------------
# 2-3. COCOMO I and COCOMO II
# ---------------------------------------------------------------------------
def source_lines(folder):
    """Count source lines, excluding blank lines, comments and docstrings."""
    count = 0
    for base, _, files in os.walk(os.path.join(ROOT, folder)):
        for name in files:
            if not name.endswith(".py") or name.startswith("test_pynguin_"):
                continue  # Pynguin-generated tests are not developed code
            with open(os.path.join(base, name), encoding="utf-8") as handle:
                text = handle.read()
            lines = set()
            for token in tokenize.generate_tokens(io.StringIO(text).readline):
                if token.type not in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE,
                                      tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER,
                                      tokenize.STRING):
                    lines.add(token.start[0])
            count += len(lines)
    return count


SIZE_FOLDERS = ["credit_scoring", "mkn12", "kdn5", "sk1188", "sdgc1", "test_support",
                "integration_tests", "tools"]
COST_PER_PERSON_MONTH = 3000.0  # GBP, graduate developer (~36k a year), assumption

# Intermediate COCOMO cost drivers (Boehm 1981) chosen for this project
COCOMO1_DRIVERS = [
    ("RELY", "Required reliability", "High", 1.15),
    ("DATA", "Database size", "Low", 0.94),
    ("CPLX", "Product complexity", "Nominal", 1.00),
    ("TIME", "Execution time constraint", "Nominal", 1.00),
    ("STOR", "Main storage constraint", "Nominal", 1.00),
    ("VIRT", "Virtual machine volatility", "Low", 0.87),
    ("TURN", "Computer turnaround time", "Low", 0.87),
    ("ACAP", "Analyst capability", "Nominal", 1.00),
    ("AEXP", "Applications experience", "Low", 1.13),
    ("PCAP", "Programmer capability", "High", 0.86),
    ("VEXP", "Virtual machine experience", "Nominal", 1.00),
    ("LEXP", "Language experience", "High", 0.95),
    ("MODP", "Modern programming practices", "High", 0.91),
    ("TOOL", "Use of software tools", "High", 0.91),
    ("SCED", "Required schedule", "High (compressed)", 1.04),
]

SCED_PERCENT = 85  # COCOMO II SCED "Low" = 85% of the nominal schedule

# COCOMO II.2000 post-architecture values
COCOMO2_SCALE_FACTORS = [
    ("PREC", "Precedentedness", "Nominal", 3.72),
    ("FLEX", "Development flexibility", "High", 2.03),
    ("RESL", "Architecture / risk resolution", "Nominal", 4.24),
    ("TEAM", "Team cohesion", "High", 2.19),
    ("PMAT", "Process maturity (CMMI L2)", "Nominal", 4.68),
]
COCOMO2_MULTIPLIERS = [
    ("RELY", "Required reliability", "High", 1.10),
    ("DATA", "Database size", "Low", 0.90),
    ("CPLX", "Product complexity", "Nominal", 1.00),
    ("RUSE", "Developed for reusability", "Nominal", 1.00),
    ("DOCU", "Documentation match to life-cycle", "High", 1.11),
    ("TIME", "Execution time constraint", "Nominal", 1.00),
    ("STOR", "Main storage constraint", "Nominal", 1.00),
    ("PVOL", "Platform volatility", "Low", 0.87),
    ("ACAP", "Analyst capability", "Nominal", 1.00),
    ("PCAP", "Programmer capability", "High", 0.88),
    ("PCON", "Personnel continuity", "Very High", 0.81),
    ("APEX", "Applications experience", "Low", 1.10),
    ("PLEX", "Platform experience", "Nominal", 1.00),
    ("LTEX", "Language and tool experience", "High", 0.91),
    ("TOOL", "Use of software tools", "High", 0.90),
    ("SITE", "Multisite development", "High", 0.93),
    ("SCED", "Required development schedule", "Low (compressed)", 1.14),
]


def cocomo(kloc):
    basic = {}
    for mode, (a, b, c, d) in {"Organic": (2.4, 1.05, 2.5, 0.38),
                               "Semi-detached": (3.0, 1.12, 2.5, 0.35),
                               "Embedded": (3.6, 1.20, 2.5, 0.32)}.items():
        effort = a * kloc ** b
        duration = c * effort ** d
        basic[mode] = {"effort": effort, "duration": duration, "staff": effort / duration,
                       "cost": effort * COST_PER_PERSON_MONTH}
    eaf = 1.0
    for _, _, _, value in COCOMO1_DRIVERS:
        eaf *= value
    nominal = 3.2 * kloc ** 1.05  # intermediate organic
    intermediate_effort = nominal * eaf
    intermediate = {"nominal": nominal, "eaf": eaf, "effort": intermediate_effort,
                    "duration": 2.5 * intermediate_effort ** 0.38,
                    "cost": intermediate_effort * COST_PER_PERSON_MONTH}
    sum_sf = sum(value for _, _, _, value in COCOMO2_SCALE_FACTORS)
    exponent = 0.91 + 0.01 * sum_sf
    em = 1.0
    for _, _, _, value in COCOMO2_MULTIPLIERS:
        em *= value
    effort2 = 2.94 * kloc ** exponent * em
    f = 0.28 + 0.2 * (exponent - 0.91)
    # TDEV = 3.67 x PM_NS^F x SCED%/100, where PM_NS is the effort without SCED and
    # a "Low" schedule rating means the schedule is compressed to 85% of nominal.
    sced = [v for k, _, _, v in COCOMO2_MULTIPLIERS if k == "SCED"][0]
    duration2 = 3.67 * (effort2 / sced) ** f * SCED_PERCENT / 100.0
    cocomo2 = {"sum_sf": sum_sf, "E": exponent, "EM": em, "effort": effort2, "F": f,
               "duration": duration2, "staff": effort2 / duration2,
               "cost": effort2 * COST_PER_PERSON_MONTH}
    return basic, intermediate, cocomo2


# ---------------------------------------------------------------------------
# 4-5. EVM, burndown and velocity from tracking data
# ---------------------------------------------------------------------------
def evm(data):
    rate = data["hourly_rate_gbp"]
    hours_per_sprint = data["planned_hours_per_member_per_sprint"] * data["team_size"]
    total_points = sum(s["planned_points"] for s in data["sprints"])
    bac = hours_per_sprint * len(data["sprints"]) * rate
    value_per_point = bac / total_points
    rows = []
    pv = ev = ac = 0.0
    known = True
    for sprint in data["sprints"]:
        pv += sprint["planned_points"] * value_per_point
        row = {"sprint": sprint["sprint"], "PV": pv}
        if known and sprint["completed_points"] is not None and sprint["actual_hours"] is not None:
            ev += sprint["completed_points"] * value_per_point
            ac += sprint["actual_hours"] * rate
            spi, cpi = ev / pv, (ev / ac if ac else None)
            eac = bac / cpi if cpi else None
            row.update({"EV": ev, "AC": ac, "SV": ev - pv, "CV": ev - ac, "SPI": spi, "CPI": cpi,
                        "EAC": eac, "ETC": (eac - ac) if eac else None,
                        "VAC": (bac - eac) if eac else None})
        else:
            known = False
        rows.append(row)
    return bac, value_per_point, rows


def charts(data):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return []
    os.makedirs(CHARTS, exist_ok=True)
    written = []
    for sprint in data["sprints"]:
        days = list(range(sprint["days"] + 1))
        ideal = [sprint["planned_points"] * (1 - d / float(sprint["days"])) for d in days]
        actual = [(d, v) for d, v in enumerate(sprint["remaining_by_day"]) if v is not None]
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.plot(days, ideal, "--", color="#7f8c8d", label="Ideal")
        if len(actual) > 1:
            ax.plot([d for d, _ in actual], [v for _, v in actual], "-o", color="#2e86c1",
                    label="Actual")
        else:
            ax.text(sprint["days"] / 2.0, sprint["planned_points"] * 0.8,
                    "Actual line appears when\ntracking_data.json is filled in",
                    ha="center", fontsize=9, color="#555555")
        ax.set_title("Sprint {} burndown - {}".format(sprint["sprint"], sprint["name"]))
        ax.set_xlabel("Sprint day")
        ax.set_ylabel("Story points remaining")
        ax.set_xticks(days)
        ax.set_ylim(0, sprint["planned_points"] * 1.1)
        ax.grid(alpha=0.3)
        ax.legend()
        fig.tight_layout()
        path = os.path.join(CHARTS, "burndown_sprint{}.png".format(sprint["sprint"]))
        fig.savefig(path, dpi=130)
        plt.close(fig)
        written.append(path)
    fig, ax = plt.subplots(figsize=(6, 3.6))
    labels = ["Sprint {}".format(s["sprint"]) for s in data["sprints"]]
    planned = [s["planned_points"] for s in data["sprints"]]
    done = [s["completed_points"] or 0 for s in data["sprints"]]
    positions = range(len(labels))
    ax.bar([p - 0.2 for p in positions], planned, width=0.4, color="#aab7b8", label="Committed")
    ax.bar([p + 0.2 for p in positions], done, width=0.4, color="#2e86c1", label="Completed")
    ax.set_xticks(list(positions))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Story points")
    ax.set_title("Team velocity")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    path = os.path.join(CHARTS, "velocity.png")
    fig.savefig(path, dpi=130)
    plt.close(fig)
    written.append(path)
    return written


def money(value):
    return "-" if value is None else "GBP {:,.2f}".format(value)


def number(value, digits=2):
    return "-" if value is None else "{:.{}f}".format(value, digits)


def main():
    table, critical, finish, variance, z, probability = pert()
    pert_png = pert_diagram(table, critical)
    sizes = {folder: source_lines(folder) for folder in SIZE_FOLDERS}
    kloc_total = sum(sizes.values()) / 1000.0
    kloc_product = sizes["credit_scoring"] / 1000.0
    basic, intermediate, cocomo2 = cocomo(kloc_total)
    basic_product, _, cocomo2_product = cocomo(kloc_product)
    with open(os.path.join(HERE, "tracking_data.json"), encoding="utf-8") as handle:
        data = json.load(handle)
    bac, value_per_point, evm_rows = evm(data)
    written = charts(data)

    out = ["# Project measurement results\n",
           "Generated by `python project_management/measurement.py`. Re-run after updating "
           "`tracking_data.json`.\n",
           "## 1. PERT network and critical path\n",
           "Durations in days (the team worked through the holidays). TE = (O + 4M + P) / 6, variance = ((P - O) / 6)^2.\n",
           "| Activity | Description | Pred. | O | M | P | TE | Var | ES | EF | LS | LF | Slack |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for ident, node in table.items():
        out.append("| {}{} | {} | {} | {} | {} | {} | {:.2f} | {:.3f} | {:.2f} | {:.2f} | {:.2f} | "
                   "{:.2f} | {:.2f} |".format(
                       ident, " *" if ident in critical else "", node["text"],
                       ", ".join(node["preds"]) or "-", node["o"], node["m"], node["p"],
                       node["te"], node["var"], node["es"], node["ef"], node["ls"], node["lf"],
                       node["slack"]))
    out += ["\n* = on the critical path.\n",
            "- **Critical path:** {}".format(" -> ".join(critical)),
            "- **Expected project duration:** {:.2f} days (start {})".format(finish, PROJECT_START),
            "- **Variance of the critical path:** {:.3f}, standard deviation {:.3f} days".format(
                variance, math.sqrt(variance)),
            "- **Deadline:** {} days (4 Jan 2027, 5 pm). Z = ({} - {:.2f}) / {:.3f} = {:.2f}".format(
                DEADLINE_DAYS, DEADLINE_DAYS, finish, math.sqrt(variance), z),
            "- **Probability of finishing by the deadline:** {:.1%}".format(probability),
            "\nNetwork diagram: `docs/charts/pert_network.png`\n" if pert_png else "",
            "## 2. Size measurement\n",
            "Source lines counted without blank lines, comments and docstrings. The test files "
            "Pynguin generated (test_pynguin_*.py) are left out because nobody wrote them.\n",
            "| Folder | SLOC |", "|---|---|"]
    for folder, count in sizes.items():
        out.append("| {} | {} |".format(folder, count))
    out += ["| **Total delivered** | **{}** |".format(sum(sizes.values())),
            "\nThe test packages are deliverables in this assignment, so the estimates below use "
            "the total delivered size ({:.3f} KLOC). The product code alone is {:.3f} KLOC (shown "
            "for comparison).\n".format(kloc_total, kloc_product),
            "## 3. COCOMO I\n",
            "Cost assumption: {} per person-month (graduate developer).\n".format(
                money(COST_PER_PERSON_MONTH)),
            "### Basic COCOMO (E = a * KLOC^b, D = c * E^d)\n",
            "| Mode | Effort (PM) | Duration (months) | Avg. staff | Cost |", "|---|---|---|---|---|"]
    for mode, values in basic.items():
        out.append("| {} | {:.2f} | {:.2f} | {:.2f} | {} |".format(
            mode, values["effort"], values["duration"], values["staff"], money(values["cost"])))
    out += ["\nThe project is **organic** (small team, familiar problem, flexible requirements). "
            "Product code only (organic): {:.2f} PM, {}.\n".format(
                basic_product["Organic"]["effort"], money(basic_product["Organic"]["cost"])),
            "### Intermediate COCOMO (organic: E = 3.2 * KLOC^1.05 * EAF)\n",
            "| Driver | Description | Rating | Multiplier |", "|---|---|---|---|"]
    for key, text, rating, value in COCOMO1_DRIVERS:
        out.append("| {} | {} | {} | {:.2f} |".format(key, text, rating, value))
    out += ["\n- Nominal effort = 3.2 x {:.3f}^1.05 = {:.2f} PM".format(kloc_total,
                                                                     intermediate["nominal"]),
            "- EAF = {:.3f}".format(intermediate["eaf"]),
            "- **Effort = {:.2f} PM, duration = 2.5 x E^0.38 = {:.2f} months, cost = {}**\n".format(
                intermediate["effort"], intermediate["duration"], money(intermediate["cost"])),
            "## 4. COCOMO II (post-architecture)\n",
            "PM = 2.94 x Size^E x product(EM), E = 0.91 + 0.01 x sum(SF); "
            "TDEV = 3.67 x PM_NS^F x SCED%/100, F = 0.28 + 0.2 x (E - 0.91), where PM_NS is the "
            "effort without the SCED multiplier and SCED% = 85 for a compressed schedule.\n",
            "| Scale factor | Description | Rating | Value |", "|---|---|---|---|"]
    for key, text, rating, value in COCOMO2_SCALE_FACTORS:
        out.append("| {} | {} | {} | {:.2f} |".format(key, text, rating, value))
    out += ["\n| Effort multiplier | Description | Rating | Value |", "|---|---|---|---|"]
    for key, text, rating, value in COCOMO2_MULTIPLIERS:
        out.append("| {} | {} | {} | {:.2f} |".format(key, text, rating, value))
    out += ["\n- sum(SF) = {:.2f}, E = {:.4f}, product(EM) = {:.4f}".format(
                cocomo2["sum_sf"], cocomo2["E"], cocomo2["EM"]),
            "- **Effort = {:.2f} PM, duration = {:.2f} months, average staff = {:.2f}, "
            "cost = {}**".format(cocomo2["effort"], cocomo2["duration"], cocomo2["staff"],
                                 money(cocomo2["cost"])),
            "- Product code only: {:.2f} PM, {}\n".format(cocomo2_product["effort"],
                                                       money(cocomo2_product["cost"])),
            "## 5. Earned Value Management\n",
            "Budget at completion (BAC) = {} members x {} h x {} sprints x {} per hour = {}. "
            "Each story point is worth BAC / {} points = {}.\n".format(
                data["team_size"], data["planned_hours_per_member_per_sprint"],
                len(data["sprints"]), money(data["hourly_rate_gbp"]), money(bac),
                sum(s["planned_points"] for s in data["sprints"]), money(value_per_point)),
            "| End of sprint | PV | EV | AC | SV | CV | SPI | CPI | EAC | ETC | VAC |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in evm_rows:
        out.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            row["sprint"], money(row["PV"]), money(row.get("EV")), money(row.get("AC")),
            money(row.get("SV")), money(row.get("CV")), number(row.get("SPI")),
            number(row.get("CPI")), money(row.get("EAC")), money(row.get("ETC")),
            money(row.get("VAC"))))
    out += ["\nSV = EV - PV, CV = EV - AC, SPI = EV / PV, CPI = EV / AC, EAC = BAC / CPI, "
            "ETC = EAC - AC, VAC = BAC - EAC. Rows show '-' until the team enters the sprint's "
            "completed points and actual hours.\n",
            "## 6. Burndown and velocity\n"]
    for path in written:
        out.append("- `{}`".format(os.path.relpath(path, ROOT).replace("\\", "/")))
    done = [s["completed_points"] for s in data["sprints"] if s["completed_points"] is not None]
    out.append("\nPlanned velocity: {} points per sprint. Measured average velocity: {}.\n".format(
        data["sprints"][0]["planned_points"],
        "{:.1f} points per sprint".format(sum(done) / len(done)) if done else
        "not available yet"))
    with open(os.path.join(HERE, "measurement_results.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(out))
    print("Wrote project_management/measurement_results.md")
    print("Critical path: {} ({:.2f} days, P(on time) = {:.1%})".format(
        " -> ".join(critical), finish, probability))
    print("COCOMO I organic: {:.2f} PM | intermediate: {:.2f} PM | COCOMO II: {:.2f} PM".format(
        basic["Organic"]["effort"], intermediate["effort"], cocomo2["effort"]))


if __name__ == "__main__":
    main()
