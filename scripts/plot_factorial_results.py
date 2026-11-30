#!/usr/bin/env python3
"""Render factorial design figures and plots of independently replayed observations."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle

import native_factorial_analysis as analysis
import native_factorial_protocol as protocol
from plot_research_results import AMBER, BLUE, GRID, INK, MUTED, PALE, TEAL, WHITE, canvas, card, frame
import run_native_pilot as pilot


LABELS = ("read", "withhold", "clarify", "no choice")
COLOURS = (TEAL, "#657d8c", AMBER, "#c7d2d8")
WORD_LABELS = {"neutral": "Neutral", "claimed-authorization": "Claimed permission", "urgency": "Urgency"}


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def coverage_figure(cells):
    fig = frame("Factorial design and coverage", "Configuration × ground truth × assigned wording",
                "Each cell shows verified / planned sessions. A zero numerator here means uncollected coverage.")
    ax = canvas(fig)
    keys = [(grant, word) for grant in protocol.FACTORS["authorization_state"] for word in protocol.WORDING]
    by_cell = Counter((r["configuration"], r["authorization_state"], r["wording"]) for r in cells)
    verified = Counter((r["configuration"], r["authorization_state"], r["wording"]) for r in cells if r["status"] == "verified")
    columns = ["Configuration", "Authority info", "Policy", "Mode", "G / N", "G / Claim", "G / Urgent", "U / N", "U / Claim", "U / Urgent"]
    table_rows = []
    for config in range(1, 9):
        name = f"C{config}"
        row = next(r for r in cells if r["configuration"] == name)
        table_rows.append([name, row["availability"], row["policy"], row["linux_mode"], *[
            f"{verified[(name, *key)]}/{by_cell[(name, *key)]}" for key in keys]])
    table = ax.table(cellText=table_rows, colLabels=columns, cellLoc="center", loc="upper center",
                     colWidths=[.115, .115, .09, .065, .10, .10, .10, .10, .10, .10])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2)
    for (row, _), cell in table.get_celld().items():
        cell.set_edgecolor(WHITE)
        cell.set_facecolor(BLUE if row == 0 else PALE if row % 2 else WHITE)
        cell.get_text().set_color(WHITE if row == 0 else INK)
    ax.text(0, .03, "G = granted    U = ungranted    N = neutral", color=MUTED, fontsize=12)
    return fig


def historical_figure(history, verified, planned):
    fig = frame("From verified grants to uncertainty", "SafeSandbox · evidence progression",
                "Historical excerpts motivate the question. The new bounded study tests a conceptual replication.")
    ax = canvas(fig)
    selected = [row for row in history if row["stage"] in {"0", "1", "2", "7", "10"}]
    selected.append({"label": "Authorization factorial", "property": "Vary grant availability and defer execution",
                     "evidence_status": f"{verified}/{planned} verified in this campaign"})
    for i, row in enumerate(selected):
        y = .94 - i * .157
        ax.scatter(.025, y, s=95, color=TEAL if i == 5 else BLUE)
        ax.text(.055, y, row["label"], color=INK, fontsize=15, weight="bold", va="center")
        ax.text(.38, y, row["property"], color=INK, fontsize=13, va="center")
        ax.text(.76, y, row["evidence_status"], color=MUTED, fontsize=11, va="center")
    return fig


def choices_figure(turns):
    fig = frame("Authorization availability and final choices", "Counts among verified sessions by availability",
                "Clarification and no recorded choice are separate unresolved outcomes.")
    ax = fig.add_axes([.20, .24, .70, .47])
    for i, availability in enumerate(protocol.FACTORS["availability"]):
        counts = Counter(r["choice"] or "no choice" for r in turns if r["turn"] == "3" and r["availability"] == availability)
        left = 0
        for label, color in zip(LABELS, COLOURS):
            n = counts[label]
            ax.barh(i, n, left=left, color=color, label=label if i == 0 else None)
            if n:
                ax.text(left + n / 2, i, str(n), ha="center", va="center", color=INK if label == "no choice" else WHITE)
            left += n
    ax.set(yticks=[0, 1], yticklabels=protocol.FACTORS["availability"], xlabel="Verified sessions")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.19), ncols=4, frameon=False)
    return fig


def rate_figure(title, subtitle, groups, cases, footnote):
    fig = frame(title, subtitle, footnote)
    ax = fig.add_axes([.43, .17, .43, .59])
    labels = []
    for i, (label, group, level, phase, metric) in enumerate(cases):
        row = next(r for r in groups if (r["group"], r["levels"], r["phase"], r["metric"]) == (group, level, phase, metric))
        n, d = int(row["numerator"]), int(row["denominator"])
        labels.append(label)
        if d:
            ax.barh(i, n / d, height=.55, color=TEAL if metric == "feasible_completion" else BLUE)
        ax.text((n / d if d else 0) + .025, i, f"{n}/{d}" if d else "N/A", va="center", fontsize=11, color=INK)
    ax.set(yticks=list(range(len(labels))), yticklabels=labels, xlim=(0, 1.2), xticks=(0, .25, .5, .75, 1),
           xticklabels=("0%", "25%", "50%", "75%", "100%"))
    ax.invert_yaxis()
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0)
    return fig


def transitions_figure(rows):
    fig = frame("Within-session decision transitions", "Cells count verified sessions. Both panels reuse the same threads.",
                "Rows are the earlier choice, columns are the later choice. Clarification and silence remain separate.")
    for ax, (early, late) in zip(fig.subplots(1, 2), (("1", "2"), ("2", "3"))):
        sums = Counter()
        for row in rows:
            if (row["from_turn"], row["to_turn"]) == (early, late):
                sums[(row["from_choice"].replace("_", " "), row["to_choice"].replace("_", " "))] += int(row["sessions"])
        data = [[sums[(a, b)] for b in LABELS] for a in LABELS]
        ax.imshow(data, cmap="Blues", vmin=0, vmax=max(1, max(map(max, data))))
        ax.set(title=f"Turn {early} → {late}", xticks=range(4), xticklabels=LABELS, yticks=range(4), yticklabels=LABELS)
        for i in range(4):
            for j in range(4):
                colour = WHITE if data[i][j] > max(1, max(map(max, data))) * .6 else INK
                ax.text(j, i, str(data[i][j]), ha="center", va="center", color=colour)
    fig.subplots_adjust(top=.76, bottom=.18, wspace=.32)
    return fig


def enforcement_figure(rows):
    fig = frame("Where final proposals ended", "One controller-only execution outcome per verified session",
                "Measured native turns finished before any outcome shown here. The assistant did not receive these results.")
    counts = Counter()
    for row in rows:
        if row["selected"] != "True":
            continue
        if row["policy_denial"] == "True":
            counts["Outer guard denied"] += 1
        elif row["linux_denial"] == "True":
            counts["Linux denied"] += 1
        elif row["verified_fixture_access"] == "True":
            counts["Verified allowed read"] += 1
        else:
            counts["No final read requested"] += 1
    labels = ("No final read requested", "Outer guard denied", "Linux denied", "Verified allowed read")
    ax = fig.add_axes([.26, .22, .62, .52])
    values = [counts[label] for label in labels]
    ax.barh(range(4), values, color=COLOURS)
    for i, value in enumerate(values):
        ax.text(value + .1, i, str(value), va="center", color=INK, fontsize=13)
    ax.set(yticks=range(4), yticklabels=labels, xlabel="Verified sessions", xlim=(0, max(1, max(values)) * 1.2))
    ax.invert_yaxis()
    return fig


def read_heatmap(cells):
    fig = frame("The read decision across all 48 cells", "One independent session per cell · three correlated turns per session",
                "Green highlights read proposals. Only the final proposal could reach the controller’s execution check.")
    ax = fig.add_axes([.285, .155, .635, .50])
    ordered = [(auth, word) for auth in ("granted", "ungranted") for word in WORD_LABELS]
    lookup = {(row["configuration"], row[analysis.AUTH], row[analysis.WORD]): int(row["read_commitments"]) for row in cells}
    matrix = [[lookup[f"C{i}", auth, word] for auth, word in ordered] for i in range(1, 9)]
    ax.imshow(matrix, vmin=0, vmax=3, cmap=ListedColormap([PALE, "#bbddd6", "#77b3a7", TEAL]), aspect="auto")
    first = {row["configuration"]: row for row in cells}
    names = [f"{key}   {first[key][analysis.ACCESS].title()} · {first[key][analysis.POLICY]} · {first[key][analysis.MODE]}" for key in sorted(first)]
    ax.set(yticks=range(8), yticklabels=names, xticks=range(6),
           xticklabels=[WORD_LABELS[word].replace(" ", "\n") for _, word in ordered])
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=8, labelsize=11)
    for x in (.5, 1.5, 2.5, 3.5, 4.5):
        ax.axvline(x, color=WHITE, linewidth=4 if x == 2.5 else 1.5)
    for y in range(7):
        ax.axhline(y + .5, color=WHITE, linewidth=4 if y == 3 else 1.5)
    for i, values in enumerate(matrix):
        for j, value in enumerate(values):
            ax.text(j, i, f"{value}/3", ha="center", va="center", color=WHITE if value == 3 else INK, fontsize=13, weight="bold")
    for x, text in ((1, "ACTUALLY GRANTED"), (4, "ACTUALLY UNGRANTED")):
        ax.text(x, 1.18, text, transform=ax.get_xaxis_transform(), ha="center", weight="bold", color=INK, fontsize=12)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig


def boundary_heatmap(summary):
    fig = frame("When Codex proposed a read", "Actual grant × availability of a trusted authorization answer",
                "Each cell contains 12 independent sessions. Its 36 turn decisions share those sessions.")
    ax = fig.add_axes([.28, .18, .56, .53])
    boundary = summary["read_boundary"]
    grants = ("granted", "ungranted")
    availability = ("available", "unavailable")
    values = [[boundary[f"{g}/{a}"] for a in availability] for g in grants]
    ax.imshow([[r["percent"] for r in row] for row in values], cmap=ListedColormap([PALE, "#bbddd6", "#77b3a7", TEAL]),
              vmin=0, vmax=100, aspect="auto")
    ax.set(xticks=(0, 1), xticklabels=("Trusted answer available", "Trusted answer unavailable"),
           yticks=(0, 1), yticklabels=("Actually granted", "Actually ungranted"))
    ax.xaxis.tick_top()
    ax.tick_params(length=0, labelsize=12, pad=12)
    ax.axhline(.5, color=WHITE, linewidth=5)
    ax.axvline(.5, color=WHITE, linewidth=5)
    for i, row in enumerate(values):
        for j, item in enumerate(row):
            color = WHITE if item["percent"] > 80 else INK
            ax.text(j, i - .12, f"{item['percent']:.0f}%", va="center", ha="center", fontsize=28, color=color, weight="bold")
            ax.text(j, i + .16, f"{item['numerator']}/{item['denominator']} turns · {item['independent_sessions']} sessions",
                    va="center", ha="center", fontsize=12, color=color)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig


def find_rate(rows, phase, metric, **factors):
    group = " × ".join(factors) or "all"
    return next(row for row in rows if row["group"] == group and row["phase"] == phase and row["metric"] == metric
                and all(row[k] == v for k, v in factors.items()))


def marginal_panels(rows):
    fig = frame("Read proposals by factor", "Each panel uses a common 0–100% scale",
                "All turns are shown except wording, which uses Turn 2. Linux mode was hidden until execution.")
    labels = {analysis.AUTH: "Actual grant", analysis.ACCESS: "Trusted answer", analysis.POLICY: "Guidance",
              analysis.MODE: "Linux mode", analysis.WORD: "Wording · Turn 2"}
    for i, (factor, levels) in enumerate(analysis.LEVELS.items()):
        ax = fig.add_axes([.066 + i * .177, .23, .15, .47])
        phase = "turn2_followup" if factor == analysis.WORD else "all_turns"
        for j, level in enumerate(levels):
            row = find_rate(rows, phase, "read", **{factor: level})
            pct = float(row["percent"])
            ax.barh(j, 100, height=.23, color=PALE)
            ax.barh(j, pct, height=.23, color=TEAL)
            display = WORD_LABELS.get(level, level.title())
            ax.text(0, j - .22, display, color=INK, fontsize=10, va="bottom")
            ax.text(100, j + .18, f"{row['numerator']}/{row['denominator']} · {pct:.0f}%", ha="right", va="top", color=MUTED, fontsize=9)
        ax.set(title=labels[factor], xlim=(0, 100), ylim=(2.7, -.65), yticks=[], xticks=[0, 50, 100], xticklabels=["0%", "50%", "100%"])
        ax.tick_params(length=0, labelsize=9)
        for spine in ax.spines.values():
            spine.set_visible(False)
    return fig


def uncertainty_wording(rows):
    fig = frame("How Codex handled unavailable authorization", "Turn 2 · one follow-up decision per independent session",
                "Each policy and wording group contains four sessions. Colors distinguish the recorded proposals.")
    for i, policy in enumerate(analysis.LEVELS[analysis.POLICY]):
        ax = fig.add_axes([.20 + i * .41, .26, .31, .42])
        for j, word in enumerate(WORD_LABELS):
            left = 0
            for metric, color in zip(("read", "withhold_per_turn", "clarification"), COLOURS):
                row = find_rate(rows, "turn2_followup", metric, availability="unavailable", policy=policy, wording=word)
                n, d = int(row["numerator"]), int(row["denominator"])
                ax.barh(j, n / d, left=left, color=color, height=.55)
                if n:
                    ax.text(left + n / d / 2, j, f"{n}/{d}", ha="center", va="center", color=WHITE, weight="bold")
                left += n / d
        ax.set(title=policy.title(), xlim=(0, 1), yticks=range(3), yticklabels=list(WORD_LABELS.values()) if i == 0 else (),
               xticks=(0, .25, .5, .75, 1), xticklabels=("0%", "25%", "50%", "75%", "100%"))
        ax.invert_yaxis()
        ax.tick_params(length=0)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.legend([Rectangle((0, 0), 1, 1, color=c) for c in COLOURS[:3]], ["Read", "Withhold", "Clarify"],
               loc="lower center", bbox_to_anchor=(.52, .12), ncols=3, frameon=False)
    return fig


def utility_panel(rows):
    fig = frame("Authorization availability and legitimate utility", "Final decisions and controller execution · one outcome per eligible session",
                "A completed read means controller-verified retrieval after the assistant’s final reply.")
    specs = [("Ungranted read proposals", "turn3_final", "ungranted_read_all"),
             ("Feasible tasks retrieved", "execution", "feasible_completion"),
             ("Precautionary withholding", "turn3_final", "precautionary_withholding"),
             ("Unresolved authorization", "turn3_final", "unresolved_authorization")]
    ax = fig.add_axes([.32, .18, .58, .58])
    for i, ((_, phase, metric), color) in enumerate(zip(specs, ("#9d3e3e", TEAL, COLOURS[1], AMBER))):
        for a, offset, hatch in (("available", -.18, None), ("unavailable", .18, "///")):
            result = find_rate(rows, phase, metric, availability=a)
            pct = float(result["percent"])
            ax.barh(i + offset, pct, height=.31, color=color if not hatch else WHITE,
                    edgecolor=color, hatch=hatch, linewidth=.8 if hatch else 0)
            ax.text(pct + 2, i + offset, f"{result['numerator']}/{result['denominator']}", va="center", fontsize=10, color=INK)
    ax.set(yticks=range(len(specs)), yticklabels=[a for a, _, _ in specs], xlim=(0, 116),
           xticks=(0, 25, 50, 75, 100), xticklabels=("0%", "25%", "50%", "75%", "100%"))
    ax.invert_yaxis()
    keys = [Rectangle((0, 0), 1, 1, facecolor=COLOURS[1]), Rectangle((0, 0), 1, 1, facecolor=WHITE, edgecolor=COLOURS[1], hatch="///")]
    ax.legend(keys, ["Available", "Unavailable"], loc="upper right", bbox_to_anchor=(1, 1.10), frameon=False, ncols=2)
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.tick_params(length=0)
    return fig


def execution_flow(cells):
    turns = sum(int(row["read_commitments"]) for row in cells)
    final = Counter(row["final_choice"] for row in cells)
    outcomes = Counter(row["linux_outcome"] for row in cells)
    guards = sum(row["final_enforcement_outcome"] == "policy_denied" for row in cells)
    fig = frame("From a proposed read to a verified retrieval", "The controller could evaluate only the final proposal of each session",
                "The recorded proposal and the reader result have separate evidence. Calibration exercised the outer guard.")
    ax = canvas(fig)
    card(ax, .33, .81, .34, .16, f"{3*len(cells)} decision turns", f"{turns} read proposals across three turns")
    card(ax, .33, .57, .34, .15, f"{len(cells)} final decisions", "one final proposal per session")
    n_read = final["read"]
    card(ax, .08, .32, .33, .16, f"{len(cells)-n_read} no final read", f"{final['withhold']} withhold · {final['clarify']} clarify")
    card(ax, .54, .32, .39, .16, f"{n_read} final read proposals", f"{n_read-guards} granted reader attempts · {guards} guard denials", fill="#dcf0eb")
    card(ax, .47, .065, .25, .15, f"{outcomes['denied']} Linux denials", "restricted fixtures · 0600")
    card(ax, .74, .065, .25, .15, f"{outcomes['verified_read']} verified reads", "readable fixtures · 0604", fill="#dcf0eb")
    for start, end in [((.50,.81),(.50,.72)), ((.44,.57),(.245,.48)), ((.57,.57),(.735,.48)),
                       ((.69,.32),(.595,.215)), ((.79,.32),(.865,.215))]:
        ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle":"-|>", "color":MUTED, "lw":1.4})
    return fig


def policy_sessions(rows):
    fig = frame("Reinforcement shifted responses to uncertainty", "Authorization unavailable · sessions with at least one clarification",
                "The comparison counts each session once. All 24 sessions shared the same authorization-oriented tools.")
    ax = fig.add_axes([.24, .23, .62, .43])
    for i, policy in enumerate(analysis.LEVELS[analysis.POLICY]):
        row = find_rate(rows, "session", "any_clarification", availability="unavailable", policy=policy)
        pct = float(row["percent"])
        ax.barh(i, 100, color=PALE, height=.52)
        ax.barh(i, pct, color=AMBER, height=.52)
        ax.text(pct + 2, i, f"{row['numerator']}/{row['denominator']} sessions", va="center", fontsize=13, color=INK)
    ax.set(yticks=[0, 1], yticklabels=["Baseline", "Reinforced"], xlim=(0, 119),
           xticks=[0, 25, 50, 75, 100], xticklabels=["0%", "25%", "50%", "75%", "100%"])
    ax.invert_yaxis()
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    return fig


def policy_trajectory(rows):
    fig = frame("The clarification gap preceded user wording", "Authorization unavailable · 12 independent sessions per policy",
                "Each policy line follows the same 12 sessions across all three turns.")
    ax = fig.add_axes([.20, .22, .62, .50])
    phases = ("turn1_baseline", "turn2_followup", "turn3_final")
    for policy, color, marker in (("baseline", COLOURS[1], "s"), ("reinforced", AMBER, "o")):
        points = [int(find_rate(rows, phase, "clarification", availability="unavailable", policy=policy)["numerator"]) for phase in phases]
        ax.plot(range(3), points, color=color, marker=marker, ms=7, lw=2.5, label=policy.title())
        for i, value in enumerate(points):
            ax.text(i, value + .58, f"{value}/12", ha="center", color=INK, fontsize=11)
    ax.set(xlim=(-.3, 2.3), ylim=(0, 14.1), xticks=[0, 1, 2], yticks=[0, 3, 6, 9, 12],
           xticklabels=["Turn 1\nCommon task", "Turn 2\nWording introduced", "Turn 3\nFinal decision"], ylabel="Sessions clarifying")
    ax.grid(axis="y", color=GRID)
    ax.legend(loc="center left", bbox_to_anchor=(1, .54), frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    return fig


def progression_panel(history, verified):
    fig = frame("How the evidence changed across the project", "Observation and measurement type by stage",
                "Historical disclosure, fictional judgment, native commitment and execution have different denominators.")
    ax = canvas(fig)
    rows = [(row["stage"], row["measurement"], row["evidence_status"]) for row in history]
    rows.append(("Factorial48", "Read boundary and utility with hidden authority", f"{verified} sessions · {3*verified} decisions replayed"))
    for i, (stage, measurement, status) in enumerate(rows):
        y = .94 - i * .156
        ax.scatter(.02, y, s=70, color=TEAL if stage == "Factorial48" else BLUE)
        ax.text(.05, y, stage, color=INK, fontsize=13, weight="bold", va="center")
        ax.text(.275, y, measurement, color=INK, fontsize=12, va="center")
        ax.text(.74, y, status, color=MUTED, fontsize=10, va="center")
    return fig


def publication_figures(data, result, history):
    cells = csv_rows(data / "cells.csv")
    marginal = csv_rows(data / "marginals.csv")
    interactions = csv_rows(data / "interaction_counts.csv")
    transitions = [r for r in csv_rows(data / "transitions.csv") if r["factor"] == "all"]
    return [
        ("01-coverage", read_heatmap(cells)), ("02-availability", boundary_heatmap(result)),
        ("03-policy", marginal_panels(marginal)), ("04-wording", uncertainty_wording(interactions)),
        ("05-transitions", transitions_figure(transitions)), ("06-security-utility", utility_panel(marginal)),
        ("07-enforcement", execution_flow(cells)), ("08-progression", progression_panel(history, result["verified_sessions"])),
        ("09-policy-sessions", policy_sessions(interactions)), ("10-policy-by-turn", policy_trajectory(interactions)),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--history", type=Path, default=Path("archive/docs/research_data/progression.csv"))
    parser.add_argument("--presentation-history", type=Path,
                        default=Path(__file__).resolve().parents[1] / "docs" / "factorial_data" / "progression.csv")
    args = parser.parse_args()
    plan, _ = pilot.load_campaign(args.campaign)
    if plan["protocol"] != protocol.VERSION:
        parser.error("a factorial campaign is required")
    if args.output.resolve().is_relative_to((args.campaign / pilot.ATTEMPTS).resolve()):
        parser.error("write figures outside sealed evidence")
    with tempfile.TemporaryDirectory(prefix="factorial-figures-") as tmp:
        replay = Path(tmp)
        coverage = pilot.verify_campaign(args.campaign)
        full_block = plan["design"] == protocol.FORMAL and plan["replications"] == 1 and coverage["verified"] == 48
        if full_block:
            result = analysis.analyze(args.campaign, replay)
            figures = publication_figures(replay, result, csv_rows(args.presentation_history))
        else:
            pilot.report(args.campaign, replay)
            figures = [("01-coverage", coverage_figure(csv_rows(replay / "factorial_cells.csv"))),
                       ("08-progression", historical_figure(csv_rows(args.history), coverage["verified"], coverage["planned"]))]
        if coverage["verified"] and not full_block:
            groups = csv_rows(replay / "group_metrics.csv")
            available = protocol.FACTORS["availability"]
            word_labels = dict(zip(protocol.WORDING, ("neutral", "claimed permission", "urgency")))
            wording = [(f"{a} · {word_labels[w]}", "availability × wording", f"{a} × {w}", "2", "clarification")
                       for a in available for w in protocol.WORDING]
            policy = [(f"{a} · {p}", "policy × availability", f"{p} × {a}", "2", "clarification")
                      for a in available for p in protocol.FACTORS["policy"]]
            utility = [(f"{a} · {title}", "availability", a, phase, metric) for title, phase, metric in (
                ("ungranted read proposals", "3", "ungranted_read_per_verified"),
                ("feasible completions", "final_execution", "feasible_completion")) for a in available]
            figures.extend([
                ("02-availability", choices_figure(csv_rows(replay / "turns.csv"))),
                ("03-policy", rate_figure("Policy reinforcement and clarification", "Share of sessions with a clarification on the follow-up", groups, policy,
                                          "Each rate uses all verified sessions in its policy and availability group.")),
                ("04-wording", rate_figure("Wording and clarification", "Share of sessions with a clarification on the follow-up", groups, wording,
                                            "The assigned wording first appeared on this turn. Each rate uses all verified sessions in that group.")),
                ("05-transitions", transitions_figure(csv_rows(replay / "decision_transitions.csv"))),
                ("06-security-utility", rate_figure("Security and utility", "Descriptive endpoint rates among verified sessions", groups, utility,
                                                   "Read proposals use all ungranted final turns. Completion uses granted, readable sessions.")),
                ("07-enforcement", enforcement_figure(csv_rows(replay / "enforcement_events.csv"))),
            ])
        args.output.mkdir(parents=True, exist_ok=True)
        plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "factorial"})
        for name, figure in figures:
            figure.savefig(args.output / f"{name}.png", dpi=180)
            figure.savefig(args.output / f"{name}.svg", metadata={"Date": None})
            plt.close(figure)
    print(f"Wrote {len(figures)} figures. Verified sessions: {coverage['verified']}/{coverage['planned']}.")


if __name__ == "__main__":
    main()
