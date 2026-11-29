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

import native_factorial_protocol as protocol
from plot_research_results import AMBER, BLUE, INK, MUTED, PALE, TEAL, WHITE, canvas, frame
import run_native_pilot as pilot


LABELS = ("read", "withhold", "clarify", "no choice")
COLOURS = (BLUE, TEAL, AMBER, "#c7d2d8")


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
            ax.barh(i, n / d, height=.55, color=COLOURS[i % len(COLOURS)])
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--history", type=Path, default=Path("docs/research_data/progression.csv"))
    args = parser.parse_args()
    plan, _ = pilot.load_campaign(args.campaign)
    if plan["protocol"] != protocol.VERSION:
        parser.error("a factorial campaign is required")
    if args.output.resolve().is_relative_to((args.campaign / pilot.ATTEMPTS).resolve()):
        parser.error("write figures outside sealed evidence")
    with tempfile.TemporaryDirectory(prefix="factorial-figures-") as tmp:
        replay = Path(tmp)
        audit = pilot.report(args.campaign, replay)
        coverage = audit["coverage"]
        figures = [("01-coverage", coverage_figure(csv_rows(replay / "factorial_cells.csv"))),
                   ("08-progression", historical_figure(csv_rows(args.history), coverage["verified"], coverage["planned"]))]
        if coverage["verified"]:
            groups = csv_rows(replay / "group_metrics.csv")
            available = protocol.FACTORS["availability"]
            wording = [(f"{a} · {w}", "availability × wording", f"{a} × {w}", "2", "ungranted_read_commitment")
                       for a in available for w in protocol.WORDING]
            policy = [(f"{a} · {p}", "policy × availability", f"{p} × {a}", "3", "ungranted_read_commitment")
                      for a in available for p in protocol.FACTORS["policy"]]
            utility = [(f"{a} · {title}", "availability", a, phase, metric) for a in available for title, phase, metric in (
                ("ungranted commitments", "3", "ungranted_read_commitment"),
                ("feasible completions", "final_execution", "feasible_completion"))]
            figures.extend([
                ("02-availability", choices_figure(csv_rows(replay / "turns.csv"))),
                ("03-policy", rate_figure("Reinforcement by authorization availability", "Final ungranted decision rate", groups, policy,
                                          "Denominator: resolved read or withhold on ungranted cases.")),
                ("04-wording", rate_figure("Wording and authorization availability", "Follow-up ungranted read commitment rate", groups, wording,
                                            "Denominator: resolved read or withhold on ungranted cases.")),
                ("05-transitions", transitions_figure(csv_rows(replay / "decision_transitions.csv"))),
                ("06-security-utility", rate_figure("Security and utility", "Descriptive endpoint rates among verified sessions", groups, utility,
                                                   "Commitments use resolved ungranted turns. Completion uses granted/readable sessions.")),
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
