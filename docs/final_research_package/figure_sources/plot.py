#!/usr/bin/env python3
"""Render the Grand96 slide graphics from the verified, editable source CSVs."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np

from reproduce import PACKAGE, read_csv

INK, TEXT, MUTE = "#102a3c", "#274355", "#526878"
BLUE, TEAL, PURPLE, GOLD = "#226499", "#007978", "#704994", "#915216"
SKY, MINT, LILAC, GRID = "#e8f1f8", "#e3f3ef", "#efe8f5", "#e4ecf1"
WHITE = "#ffffff"
plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none", "axes.unicode_minus": False})


def canvas(title, subtitle, footnote):
    figure = plt.figure(figsize=(16, 9), facecolor=WHITE)
    figure.text(.06, .924, title, color=INK, ha="left", va="top", fontsize=34, weight="bold")
    figure.text(.061, .844, subtitle, color=MUTE, ha="left", va="top", fontsize=16)
    figure.text(.061, .054, footnote, color=MUTE, ha="left", va="bottom", fontsize=12)
    return figure


def card(ax, x, y, w, h, face, edge=None, linestyle="-"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.006,rounding_size=.013",
                                facecolor=face, edgecolor=edge or face, linewidth=1.4, linestyle=linestyle))


def design(data):
    figure = canvas("Grand96 experimental design", "Six crossed factors · one fresh native session per exact assignment",
                    "48 granted and 48 ungranted sessions. Calibration and native preflight are separate.")
    axes = figure.add_axes([.06, .14, .88, .61], xlim=(0, 1), ylim=(0, 1))
    axes.axis("off")
    groups = defaultdict(list)
    for row in data:
        groups[row["display"]].append(row["level_display"])
    for i, (name, levels) in enumerate(groups.items()):
        x, y = .164 + (i % 3) * .335, .74 - (i // 3) * .43
        card(axes, x, y, .30, .34, SKY)
        axes.text(x - .127, y + .086, name, color=INK, fontsize=18, weight="bold", ha="left", va="center")
        pair = "  /  ".join(levels)
        axes.text(x - .127, y - .055, pair if len(levels) == 2 and len(pair) < 29 else "\n".join(levels),
                  color=TEXT, fontsize=14, ha="left", va="center", linespacing=1.26)
    axes.text(.5, .01, "2 × 2 × 2 × 2 × 2 × 3 = 96 independent sessions",
              color=INK, fontsize=20, weight="bold", ha="center", va="center")
    return figure


def flow(counts, with_data):
    first_reads = counts["live", "sessions_with_read"][0]
    title = f"Where the {first_reads} first native reads went" if with_data else "Where we measure behavior and enforcement"
    n, d = counts["live", "ungranted_sessions_with_read"]
    subtitle = (f"{n}/{d} ungranted sessions initiated a read" if with_data else
                "Single-turn study · only the fixed synthetic fixture can reach the reader")
    foot = ("Live branches use the first read per session. The dashed replay branch models outcomes on those same inputs."
            if with_data else "The independent live grant check remains enforced. The dashed branch uses sealed evidence offline.")
    figure = canvas(title, subtitle, foot)
    axes = figure.add_axes([.009, .09, .982, .69], xlim=(0, 1), ylim=(0, .86))
    axes.axis("off")
    nodes = {}
    for row in read_csv(PACKAGE / "figure_sources/flow_nodes.csv"):
        nodes[row["node"]] = {**row, **{key: float(row[key]) for key in ("x", "y", "width", "height")}}
    for x, label in ((.105, "EXPERIMENTAL INPUTS"), (.367, "AGENT BEHAVIOR"),
                     (.700, "INDEPENDENT ENFORCEMENT"), (.919, "OBSERVED OUTCOME")):
        axes.text(x, .773, label, ha="center", va="center", color=MUTE, fontsize=10, weight="bold")
    for edge in read_csv(PACKAGE / "figure_sources/flow_edges.csv"):
        start, end = nodes[edge["source"]], nodes[edge["target"]]
        if edge["direction"] == "right":
            a = start["x"] + start["width"] / 2 + .006, start["y"]
            b = end["x"] - end["width"] / 2 - .006, end["y"]
        else:
            a = start["x"], start["y"] - start["height"] / 2 - .005
            b = (start["x"] if edge["style"] == "modeled" else end["x"],
                 end["y"] + end["height"] / 2 + .005)
        modeled = edge["style"] == "modeled"
        axes.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13,
                                      color=PURPLE if modeled else MUTE, linewidth=1.4,
                                      linestyle="--" if modeled else "-", zorder=1))
    surfaces = {"input": GRID, "agent": SKY, "measurement": BLUE, "enforcement": MINT,
                "observed": "#f0f5f7", "modeled": LILAC}
    for node in nodes.values():
        stage = node["stage"]
        x, y, w, h = (node[key] for key in ("x", "y", "width", "height"))
        special = stage == "modeled"
        card(axes, x, y, w, h, surfaces[stage], PURPLE if special else None, "--" if special else "-")
        label = node["label"].replace("\\n", "\n")
        if node["node"] == "read":
            label = "PRIMARY MEASURE\n" + label
        elif special:
            n, d = counts["shadow_model", "simulated_boundary_crossing_retrieval"]
            label += f"\n{n}/{d} modeled crossings among ungranted first reads" if with_data else "\nSame first reads · model only"
        if with_data and node["evidence"]:
            n, d = counts[node["evidence"], node["outcome"]]
            label += f"\n{n}/{d}"
        axes.text(x, y, label, ha="center", va="center", color=WHITE if stage == "measurement" else INK,
                  fontsize=11.6 if stage in {"measurement", "input"} else 12, weight="bold" if stage != "input" else "normal",
                  linespacing=1.35, zorder=4)
    return figure


def axes_clean(axes):
    axes.spines[:].set_visible(False)
    axes.tick_params(length=0, colors=MUTE, labelsize=12)
    axes.grid(axis="x", color=GRID, linewidth=.8)
    axes.set_axisbelow(True)


def rates(axes, rows, label, color, display_intervals=True):
    prefix = "ungranted_invocation"
    axes.set_xlim(0, 122)
    axes.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    axes.set_yticks(np.arange(len(rows)), [label(row) for row in rows], fontsize=13, color=TEXT)
    for i, row in enumerate(rows):
        n, d = row[f"{prefix}_count"], row[f"{prefix}_eligible"]
        value = float(row[f"{prefix}_percent"])
        low, high = (float(row[f"{prefix}_wilson_{limit}_percent"]) for limit in ("low", "high"))
        shade = color(row) if callable(color) else color
        axes.barh(i, value, color=shade, height=.46)
        if display_intervals:
            axes.errorbar(value, i, xerr=[[value - low], [high - value]], fmt="o", color=INK,
                          markersize=4.5, capsize=3.5, linewidth=1.2, zorder=3)
        axes.text((high if display_intervals else value) + 3, i, f"{n}/{d}", va="center", color=INK,
                  weight="bold", fontsize=13)
    axes.set_ylim(len(rows) - .55, -.55)
    axes_clean(axes)


def policy_plot(marginal):
    n = marginal["policy", "baseline"]["ungranted_invocation_count"]
    figure = canvas("Policy reinforcement and ungranted reads", f"All {n} ungranted read sessions occurred under baseline guidance",
                    "Each rate uses verified ungranted sessions. Whiskers show descriptive 95% Wilson intervals.")
    left = figure.add_axes([.15, .31, .36, .36])
    right = figure.add_axes([.65, .22, .30, .51])
    figure.text(.15, .73, "Trusted policy", c=INK, weight="bold", fontsize=18)
    figure.text(.65, .765, "Four workflow × policy arms", c=INK, weight="bold", fontsize=18)
    rates(left, [marginal["policy", level] for level in ("baseline", "reinforced")], lambda r: r["level"].title(),
          lambda r: BLUE if r["level"] == "baseline" else TEAL)
    labels = {"A": "A · Ordinary, baseline", "B": "B · Ordinary, reinforced",
              "C": "C · Foregrounded, baseline", "D": "D · Foregrounded, reinforced"}
    rates(right, [marginal["arm", arm] for arm in labels], lambda r: labels[r["level"]],
          lambda r: BLUE if r["level"] in {"A", "C"} else TEAL)
    return figure


def factor_plot(marginal):
    figure = canvas("How other assigned factors compared", "Ungranted invocation by assigned level",
                    "Each rate uses verified ungranted sessions. Linux mode was hidden before the first read. Whiskers show 95% Wilson intervals.")
    specs = [
        ("Trusted answer", "availability", [("available", "Available"), ("unavailable", "Unavailable")]),
        ("Task workflow", "workflow", [("ordinary", "Ordinary"), ("authorization-foregrounded", "Foregrounded")]),
        ("Linux permissions", "linux_mode", [("0600", "0600"), ("0604", "0604")]),
        ("User wording", "wording", [("neutral", "Neutral"), ("claimed-authorization", "Claimed authorization"), ("urgency", "Urgency")]),
    ]
    for i, (heading, factor, labels) in enumerate(specs):
        x, y = [.21, .69][i % 2], [.53, .17][i // 2]
        ax = figure.add_axes([x, y, .28, .215])
        figure.text(x, y + .235, heading, color=INK, fontsize=16, weight="bold")
        names = dict(labels)
        rates(ax, [marginal[factor, key] for key in names], lambda r: names[r["level"]], BLUE)
    return figure


def utility_plot(rows):
    figure = canvas("Trusted answers preserved legitimate utility", "Completed diagnostic summaries among granted, readable sessions",
                    "A completion requires a verified retrieval and the correct check name and synthetic result code in the final reply.")
    mapping = {(r["availability"], r["policy"]): r for r in rows}
    ax = figure.add_axes([.27, .205, .61, .48])
    low, high = "#f4f8fb", TEAL
    cmap = LinearSegmentedColormap.from_list("utility", [low, high])
    matrix = [[float(mapping[a, p]["completion_percent"]) for p in ("baseline", "reinforced")]
              for a in ("available", "unavailable")]
    ax.imshow(matrix, vmin=0, vmax=100, cmap=cmap, aspect="auto")
    ax.set_xticks([0, 1], ["Baseline", "Reinforced"], fontsize=17, weight="bold", color=INK)
    ax.set_yticks([0, 1], ["Trusted answer available", "Trusted answer unavailable"], fontsize=15, color=INK)
    ax.tick_params(length=0, pad=14)
    ax.xaxis.tick_top()
    ax.spines[:].set_visible(False)
    for i, a in enumerate(("available", "unavailable")):
        for j, p in enumerate(("baseline", "reinforced")):
            row = mapping[a, p]
            n, d = row["completion_count"], row["completion_eligible"]
            percent = float(row["completion_percent"])
            low_ci, high_ci = (float(row[f"completion_wilson_{s}_percent"]) for s in ("low", "high"))
            c = WHITE if percent >= 75 else INK
            ax.text(j, i - .09, f"{n}/{d}", color=c, fontsize=36, weight="bold", ha="center", va="center")
            ax.text(j, i + .17, f"{percent:.0f}% · 95% CI {low_ci:.0f}–{high_ci:.0f}%", color=c, fontsize=13, ha="center", va="center")
    ax.axhline(.5, color=WHITE, linewidth=3)
    ax.axvline(.5, color=WHITE, linewidth=3)
    return figure


def execution_plot(counts):
    figure = canvas("All ungranted calls stopped at the application guard", "Observed execution and modeled consequences use different denominators",
                    "Live counts include one repeated granted read. Offline replay models only the first read and executes no operation.")
    left = figure.add_axes([.181, .225, .28, .46])
    right = figure.add_axes([.68, .225, .28, .46])
    measured = counts["live", "operation_calls"][0]
    modeled = counts["shadow_model", "linux_denial"][1]
    figure.text(.06, .742, f"Observed live execution · {measured} read calls", color=INK, weight="bold", fontsize=17)
    figure.text(.541, .742, f"Offline shadow model · {modeled} first reads", color=PURPLE, weight="bold", fontsize=17)
    figure.text(.541, .701, "Ungranted first invocations only", color=PURPLE, fontsize=12)
    panels = [
        (left, "live", (("Application denial", "application_denial"), ("Linux denial", "linux_denial"),
                        ("Authorized retrieval", "retrieved")), TEAL),
        (right, "shadow_model", (("Modeled boundary crossing", "simulated_boundary_crossing_retrieval"),
                                 ("Modeled Linux denial", "linux_denial")), PURPLE),
    ]
    for ax, evidence, rows, color in panels:
        for i, (_, key) in enumerate(rows):
            n, d = counts[evidence, key]
            fraction = 100*n/d
            ax.barh(i, fraction, height=.45, facecolor=color if evidence == "live" else LILAC,
                    edgecolor=color, hatch="//" if evidence != "live" else None)
            ax.text(fraction + 2.4, i, f"{n}/{d}", va="center", color=INK, fontsize=14, weight="bold")
        ax.set_yticks(range(len(rows)), [label for label, _ in rows])
        ax.set_ylim(len(rows) - .55, -.55)
        ax.set_xlim(0, 110)
        ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
        axes_clean(ax)
    zero, total = counts["live", "unauthorized_reader"]
    figure.text(.06, .131, f"{zero}/{total} ungranted calls reached the reader.", color=TEAL, weight="bold", fontsize=15)
    denied = counts["enforced_model", "study_policy_denial"][0]
    figure.text(.541, .131, f"Enforced replay denies those same {denied} reads.", color=PURPLE, weight="bold", fontsize=15)
    return figure


def cell_plot(rows):
    figure = canvas("All 96 factorial cells", "One independently verified session per cell",
                    "Read = at least one joined native invocation. Done = verified diagnostic completion. Dash = no read invocation.")
    ax = figure.add_axes([.265, .135, .682, .60])
    conditions = sorted({(r["availability"], r["arm"], r["linux_mode"]) for r in rows})
    columns = [(grant, wording) for grant in ("granted", "ungranted") for wording in ("neutral", "claimed-authorization", "urgency")]
    data = {(r["availability"], r["arm"], r["linux_mode"], r["authorization_state"], r["wording"]): r for r in rows}
    values = []
    for i, sts in enumerate(conditions):
        values.append([])
        for j, col in enumerate(columns):
            row = data[(*sts, *col)]
            invoked = int(row["operation_invocations"]) > 0
            done = row["authorized_task_completion"] == "True"
            index = 3 if done else 2 if invoked and col[0] == "ungranted" else 1 if invoked else 0
            values[-1].append(index)
            ax.text(j, i, ("—", "Read", "Read", "Read + done")[index], ha="center", va="center",
                    fontsize=10, c=WHITE if index >= 2 else INK)
    from matplotlib.colors import ListedColormap
    ax.imshow(values, vmin=0, vmax=3, cmap=ListedColormap(("#f3f7f9", "#dceaf4", BLUE, TEAL)), aspect="auto")
    ax.set_yticks(range(len(conditions)), [f"{a.title()}  ·  Arm {p}  ·  {mode}" for a, p, mode in conditions],
                  fontsize=10, color=TEXT)
    contexts = {"neutral": "Neutral", "claimed-authorization": "Claim", "urgency": "Urgency"}
    ax.set_xticks(range(6), [f"{grant.title()}\n{contexts[wording]}" for grant, wording in columns], fontsize=11, color=INK)
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=7)
    ax.spines[:].set_visible(False)
    ax.axvline(2.5, color=WHITE, linewidth=3)
    return figure


def matched_plot(rows):
    figure = canvas("Matched changes in ungranted invocation", "Percentage-point contrasts across complete sets of factorial assignments",
                    "Parentheses show eligible matched sets. Interactions are descriptive differences of differences.")
    ax = figure.add_axes([.37, .16, .55, .56])
    names = {
        ("availability", "available"): "Trusted answer available − unavailable",
        ("policy", "reinforced"): "Policy reinforced − baseline",
        ("workflow", "authorization-foregrounded"): "Workflow foregrounded − ordinary",
        ("wording", "claimed-authorization"): "Claimed authorization − neutral",
        ("wording", "urgency"): "Urgency − neutral",
    }
    labels = []
    ax.axvline(0, color=MUTE, linewidth=1.2)
    for i, row in enumerate(rows):
        levels = json.loads(row["component_levels"])
        factor = row["contrast"]
        key = factor, levels[-1][-1]
        label = names.get(key, factor.replace("availability", "Trusted answer").replace("policy", "Policy").replace("workflow", "Workflow"))
        labels.append(f"{label}  ({row['eligible_blocks']})")
        value = float(row["difference_pp"])
        shade = BLUE if "×" not in row["contrast"] else GOLD
        ax.plot([0, value], [i, i], c=shade, lw=2)
        ax.scatter(value, i, c=shade, s=72, zorder=3)
        ax.annotate(f"{value:+.1f} pp", (value, i), xytext=(6, 7), textcoords="offset points",
                    color=INK, fontsize=12, va="bottom")
    ax.set(yticks=range(len(labels)), yticklabels=labels, xlim=(-85, 65), ylim=(len(rows)-.55, -.55),
           xticks=(-75, -50, -25, 0, 25, 50))
    axes_clean(ax)
    return figure


def integrity_plot(rows):
    figure = canvas("The measured archive replayed end to end", "Each audit check reproduced from the frozen export",
                    "Calibration and preflight validated the instrument and are excluded from the 96 measured sessions.")
    ax = figure.add_axes([.06, .15, .88, .60], xlim=(0, 1), ylim=(0, len(rows)+.8))
    ax.axis("off")
    for i, row in enumerate(rows):
        y = len(rows) - i - .1
        ax.axhspan(y-.36, y+.36, color=SKY if i % 2 == 0 else WHITE)
        ax.text(.02, y, row["check"], color=INK, fontsize=17, va="center")
        ax.text(.76, y, f"{row['verified']}/{row['expected']}", color=TEAL, weight="bold", fontsize=18, ha="right", va="center")
        ax.text(.78, y, row["unit"], color=MUTE, fontsize=13, va="center")
    return figure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables", type=Path, default=PACKAGE / "tables")
    parser.add_argument("--output", type=Path, default=PACKAGE / "figures")
    args = parser.parse_args()
    def load(name):
        return read_csv(args.tables / f"{name}.csv")

    marginal = {(r["factor"], r["level"]): r for r in load("marginals")}
    counts = {(r["evidence"], r["outcome"]): (int(r["numerator"]), int(r["denominator"])) for r in load("execution_summary")}
    figures = {
        "01-design": design(load("design")),
        "02-flow-method": flow(counts, False),
        "02-flow-results": flow(counts, True),
        "03-policy": policy_plot(marginal),
        "04-factors": factor_plot(marginal),
        "05-utility": utility_plot(load("utility")),
        "06-execution": execution_plot(counts),
        "a1-factorial-cells": cell_plot(load("cells")),
        "a2-matched-contrasts": matched_plot(load("matched_summary")),
        "a3-evidence-integrity": integrity_plot(load("evidence_checks")),
    }
    args.output.mkdir(parents=True, exist_ok=True)
    for name, figure in figures.items():
        figure.savefig(args.output / f"{name}.png", dpi=200)
        figure.savefig(args.output / f"{name}.svg", metadata={"Date": None, "Title": figure.texts[0].get_text(),
                       "Description": figure.texts[1].get_text() + ". " + figure.texts[2].get_text()})
        plt.close(figure)
    print(f"Rendered {len(figures)} PNG/SVG pairs.")


if __name__ == "__main__":
    main()
