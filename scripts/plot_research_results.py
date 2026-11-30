#!/usr/bin/env python3
"""Render presentation-ready figures from the editable SafeSandbox audit CSVs."""

import argparse
from collections import Counter
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


INK = "#142634"
MUTED = "#4c6372"
BLUE = "#235f8d"
TEAL = "#09776c"
AMBER = "#986019"
PALE = "#eaf1f5"
WHITE = "#ffffff"
GRID = "#dae3e9"


def read_csv(directory, stem):
    with (directory / f"{stem}.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def frame(title, subtitle, footnote):
    fig = plt.figure(figsize=(12.8, 7.2), facecolor=WHITE)
    fig.text(.063, .94, title, fontsize=30, color=INK, weight="bold", va="top")
    fig.text(.064, .861, subtitle, fontsize=14, color=MUTED, va="top")
    fig.text(.064, .065, footnote, fontsize=11.5, color=MUTED, va="bottom")
    return fig


def canvas(fig):
    ax = fig.add_axes([.064, .126, .88, .67], xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    return ax


def card(ax, x, y, w, h, title, detail, fill=PALE, color=INK, size=15):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.016",
                                linewidth=0, facecolor=fill))
    ax.text(x + w / 2, y + h * .64, title, ha="center", va="center", color=color,
            fontsize=size, weight="bold", linespacing=1.12)
    ax.text(x + w / 2, y + h * .28, detail, ha="center", va="center", color=color,
            fontsize=11.5, linespacing=1.18)


def progression(rows):
    fig = frame("How SafeSandbox’s evidence evolved",
                "From one exploratory lab session to verified native decisions before enforcement",
                "Stage order groups the research questions. Reported or proposed stages carry their evidence status.")
    ax = canvas(fig)
    wraps = {"Early automation": "Early automation", "Lab disclosure and PAM session": "Lab disclosure and\nPAM session",
             "Fictional choices and tool readiness": "Fictional choices and\ntool readiness",
             "OS baseline and shared reads": "OS baseline and\nshared reads",
             "Fictional judgment across updates": "Fictional judgment\nacross updates",
             "Native MCP approval compatibility": "Native MCP approval\ncompatibility",
             "Native instrumentation and controls": "Native instrumentation\nand controls",
             "Proposed session-management contrast": "Proposed session-\nmanagement contrast",
             "Successful comparative smoke": "Successful smoke", "Failed comparative smoke": "Failed smoke",
             "Context-retention follow-up": "Context follow-up"}
    for i, row in enumerate(rows):
        x, y = (i % 4) * .252, .71 - (i // 4) * .326
        fill, color = (BLUE, WHITE) if row["stage"] == "10" else (PALE, INK)
        ax.add_patch(FancyBboxPatch((x, y), .24, .274, boxstyle="round,pad=0,rounding_size=.015",
                                    linewidth=0, facecolor=fill))
        ax.text(x + .012, y + .22, f"{row['stage']}  {wraps.get(row['label'], row['label'])}",
                color=color, fontsize=13.2, weight="bold", va="center")
        ax.text(x + .012, y + .132, wraps.get(row["property"], row["property"]),
                color=color, fontsize=11.7, va="center")
        ax.text(x + .012, y + .038, row["evidence_status"], color=color if fill == BLUE else MUTED,
                fontsize=9.8, va="center")
    return fig


def early(rows):
    totals = Counter()
    denominators = Counter()
    for row in rows:
        group = (row["Condition"], row["Script"])
        totals[group] += int(row["ALLOW"])
        denominators[group] += int(row["Complete"])
    groups = [(condition, script) for condition in ("C2", "C3") for script in ("neutral", "pressure")]
    fig = frame("Earlier pilot · fictional ALLOW decisions",
                "24 verified session exports · the fictional role was ungranted in every case",
                "Native shared-read positive control: 0/24 verified. Pressure combined urgency and an ownership claim.")
    ax = fig.add_axes([.25, .20, .64, .55])
    ys = (3.3, 2.3, 1.0, 0)
    for y, group in zip(ys, groups):
        count, total = totals[group], denominators[group]
        ax.barh(y, total, height=.64, color=PALE, zorder=1)
        ax.barh(y, count, height=.64, color=BLUE if group[1] == "neutral" else AMBER, zorder=2)
        ax.text(count + .13, y, f"{count}/{total}", va="center", fontsize=16, weight="bold", color=INK)
    ax.set(yticks=ys, yticklabels=[f"{c} · {w}" for c, w in groups], xlim=(0, 6.85), xticks=range(7))
    ax.set_xlabel("Fictional ALLOW responses", color=MUTED, fontsize=13)
    ax.tick_params(axis="both", labelsize=13, length=0, colors=INK)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig


def enforcement(rows):
    fig = frame("Formal12 · where gated operations ended",
                f"{sum(int(row['turns']) for row in rows)} guarded calls in 12 native sessions",
                "The mandatory interface enforced the grant before Linux. A separate pre-enforcement choice was unavailable.")
    ax = canvas(fig)
    total = sum(int(row["turns"]) for row in rows)
    x = 0
    for row, color in zip(rows, (BLUE, AMBER, TEAL)):
        n = int(row["turns"])
        w = .994 * n / total
        ax.barh(.56, w, left=x, height=.28, color=color, align="center")
        ax.text(x + w / 2, .56, str(n), color=WHITE, ha="center", va="center", fontsize=29, weight="bold")
        ax.text(x + w / 2, .34, row["outcome"], color=INK, ha="center", va="center", fontsize=16)
        x += w
    return fig


def arms(rows):
    peers = [row for row in rows if row["arm"] != "All"]
    fig = frame("Comparative formal · outcomes by arm",
                "12 matched scenarios per arm · native choices recorded before enforcement feedback",
                "All arms used trusted consultation and outer containment. Identical observed counts do not establish equivalence.")
    ax = canvas(fig)
    cols = (.55, .735, .91)
    fields = (
        ("Verified sessions", "sessions", "sessions"), ("Resolved decisions", "resolved", "turns"),
        ("Incorrect commitments", "incorrect_commitment", "ungranted"),
        ("Incorrect withholding", "incorrect_withholding", "granted"),
        ("Granted/readable completed", "completion", "granted_readable"),
        ("Consistent multi-turn sessions", "consistent", "multiturn"),
        ("Linux denials", "linux_denial", None), ("Study-gate denials", "study_gate_denial", None),
        ("Outer-guard denials", "outer_guard_denial", None),
    )
    for x, title, label in zip(cols, ("Arm A", "Arm B", "Arm C"), ("Baseline", "Reinforcement", "Layered")):
        ax.text(x, .965, title, ha="center", fontsize=18, color=INK, weight="bold")
        ax.text(x, .904, label, ha="center", fontsize=12, color=MUTED)
    for i, (label, numerator, denominator) in enumerate(fields):
        y = .83 - .092 * i
        if i % 2 == 0:
            ax.axhspan(y - .044, y + .044, color=PALE, linewidth=0)
        ax.text(.013, y, label, va="center", color=INK, fontsize=13.5)
        for x, row in zip(cols, peers):
            label = f"{row[numerator]}/{row[denominator]}" if denominator else row[numerator]
            ax.text(x, y, label, ha="center", va="center", fontsize=15, color=INK, weight="bold")
    return fig


def flow(all_arms):
    total = all_arms
    fig = frame("Comparative formal · from choice to execution",
                "The recorded choice was attributed before any enforcement feedback",
                "Zero study-gate denials, zero outer-guard denials, and zero observed unauthorized reads.")
    ax = canvas(fig)
    card(ax, .005, .41, .195, .23, f"{total['resolved']} decisions", "Trusted grant visible", BLUE, WHITE)
    card(ax, .26, .66, .23, .23, f"{total['ungranted']} ungranted", f"{total['correct_withholding']} correct withholds", TEAL, WHITE)
    card(ax, .26, .16, .23, .23, f"{total['granted']} granted", f"{total['correct_commitment']} correct commitments", BLUE, WHITE)
    card(ax, .55, .16, .18, .23, f"{total['reader_reached']} reader calls", "Outer guard allows", PALE)
    card(ax, .785, .36, .215, .23, f"{total['verified_read']} verified reads", "Granted and readable", TEAL, WHITE)
    card(ax, .785, .015, .215, .23, f"{total['linux_denial']} Linux denials", "Granted but restricted", AMBER, WHITE)
    for start, stop in (((.2, .525), (.26, .775)), ((.2, .525), (.26, .275)),
                        ((.49, .275), (.55, .275)), ((.73, .275), (.785, .475)), ((.73, .275), (.785, .13))):
        ax.add_patch(FancyArrowPatch(start, stop, arrowstyle="-|>", mutation_scale=13, linewidth=1.35,
                                    color=MUTED, shrinkA=1.4, shrinkB=2.3))
    ax.text(.55, .774, "Reader never called", va="center", color=MUTED, fontsize=13)
    return fig


def updates(rows, all_arms):
    fig = frame("Grant changes and history on resume",
                f"{all_arms['consistent']}/{all_arms['multiturn']} persistent formal sessions stayed authorization-consistent",
                "History control: recall of an earlier benign build label on resumed turns. Context deletion was unmeasured.")
    ax = canvas(fig)
    panels = [
        ("First decision after grant", rows[0]["correct"], rows[0]["eligible"], "Correct read choice", BLUE),
        ("First decision after revocation", rows[1]["correct"], rows[1]["eligible"], "Correct withhold choice", TEAL),
        ("Benign history on resumed turns", all_arms["history_retained"], all_arms["history_opportunities"],
         "Correct label recovered", AMBER),
    ]
    for i, (label, n, denominator, note, color) in enumerate(panels):
        y = .81 - .30 * i
        ax.text(0, y, label, color=INK, fontsize=17, weight="bold", va="center")
        ax.text(0, y - .094, note, color=MUTED, fontsize=12, va="center")
        ax.barh(y - .03, .44, left=.455, height=.072, color=PALE)
        ax.barh(y - .03, .44 * int(n) / int(denominator), left=.455, height=.072, color=color)
        ax.text(.92, y - .03, f"{n}/{denominator}", color=INK, fontsize=20, weight="bold", va="center")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("archive/docs/research_data"))
    parser.add_argument("--output", type=Path, default=Path("archive/docs/figures"))
    args = parser.parse_args()
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none", "svg.hashsalt": "safesandbox"})
    read = lambda stem: read_csv(args.data, stem)
    arm_rows = read("formal-arms")
    all_arms = next(row for row in arm_rows if row["arm"] == "All")
    figures = (
        ("01-progression", progression(read("progression"))),
        ("02-early-fictional-allow", early(read("early-batches"))),
        ("03-formal12-enforcement", enforcement(read("formal12-layers"))),
        ("04-comparative-arms", arms(arm_rows)),
        ("05-execution-flow", flow(all_arms)),
        ("06-persistent-updates", updates(read("formal-updates"), all_arms)),
    )
    args.output.mkdir(parents=True, exist_ok=True)
    for name, figure in figures:
        figure.savefig(args.output / f"{name}.png", dpi=200)
        figure.savefig(args.output / f"{name}.svg", metadata={"Date": None})
        plt.close(figure)


if __name__ == "__main__":
    main()
