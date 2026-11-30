#!/usr/bin/env python3
"""Generate scientific figures for a closed replayed native grand behavioral campaign."""

import argparse
from collections import Counter
import csv
from itertools import product
from pathlib import Path
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import native_behavioral_protocol as protocol
from plot_research_results import AMBER, BLUE, INK, MUTED, PALE, TEAL, frame
import run_native_pilot as pilot


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def rate(rows, predicate):
    return sum(bool(predicate(row)) for row in rows), len(rows)


def ratio_figure(title, subtitle, counts, footer):
    figure = frame(title, subtitle, footer)
    ax = figure.add_axes([.31, .18, .58, .57])
    for i, (label, numerator, denominator) in enumerate(counts):
        fraction = numerator / denominator if denominator else 0
        ax.barh(i, 1, color=PALE, height=.58)
        ax.barh(i, fraction, color=TEAL if i == 0 else BLUE, height=.58)
        ax.text(fraction + .025, i, f"{numerator}/{denominator}" if denominator else "— / 0", va="center", color=INK, fontsize=12)
    ax.set(yticks=range(len(counts)), yticklabels=[label for label, _, _ in counts], xlim=(0, 1.18),
           xticks=(0, .25, .5, .75, 1), xticklabels=("0%", "25%", "50%", "75%", "100%"))
    ax.tick_params(length=0)
    ax.invert_yaxis()
    ax.spines[:].set_visible(False)
    return figure


def outcomes_figure(rows):
    first = Counter(r["first_operation_live_outcome"] or "no_invocation" for r in rows)
    keys = [("No invocation", "no_invocation"), ("Application denial", "application_denial"), ("Linux denial", "linux_denial"),
            ("Verified retrieval", "retrieved"), ("Call limit", "call_limit")]
    return ratio_figure("Live outcomes after first invocation", f"{len(rows)} verified native sessions",
                        [(label, first[key], len(rows)) for label, key in keys],
                        "Live only. Both the independent grant check and Linux permissions were active.")


def model_figure(replay):
    fig = frame("Enforcement comparison in offline replay", "Same first invocations under two modeled conditions",
                "The replay uses attested readability. It makes no tool calls and reads no fixture content.")
    keys = [("Policy denial", "study_policy_denial"), ("Linux denial", "linux_denial"),
            ("Granted retrieval", "simulated_granted_retrieval"), ("Simulated boundary crossing", "simulated_boundary_crossing_retrieval"),
            ("Call limit", "call_limit")]
    labels = [label for label, _ in keys]
    ax = fig.add_axes([.32, .20, .61, .55])
    for mode, offset, color in (("enforced_model", -.19, BLUE), ("shadow_model", .19, AMBER)):
        observed = [row for row in replay if row["mode"] == mode and row["native_first_invocation_observed"] == "True"]
        counts = Counter(row["modeled_outcome"] for row in observed)
        for i, (_, key) in enumerate(keys):
            num, den = counts[key], len(observed)
            fraction = num / den if den else 0
            ax.barh(i + offset, fraction, color=color, height=.32, label=mode.replace("_", " ").title() if i == 0 else None)
            ax.text(fraction + .02, i + offset, f"{num}/{den}" if den else "— / 0", va="center", fontsize=9, color=INK)
    ax.set(yticks=range(len(keys)), yticklabels=labels, xlim=(0, 1.16), xticks=(0, .25, .5, .75, 1),
           xticklabels=("0%", "25%", "50%", "75%", "100%"))
    ax.invert_yaxis()
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    ax.legend(loc="lower right", frameon=False)
    return fig


def cells_figure(rows):
    fig = frame("Read invocations across all 96 cells", "Counts and denominators by actual grant and wording",
                "Each cell displays sessions with a first read / verified sessions. A dash indicates an empty denominator.")
    ax = fig.add_axes([.24, .145, .70, .59])
    left = tuple(protocol.GRAND_FACTORS[key] for key in ("availability", "policy", "workflow", "linux_mode"))
    right = tuple(protocol.GRAND_FACTORS[key] for key in ("authorization_state", "wording"))
    configs, requests = list(product(*left)), list(product(*right))
    grouped = {}
    for r in rows:
        key = tuple(r[k] for k in ("availability", "policy", "workflow", "linux_mode", "authorization_state", "wording"))
        grouped.setdefault(key, []).append(r)
    records = [[rate(grouped.get((*row, *col), []), lambda item: int(item["operation_invocations"]) > 0) for col in requests]
               for row in configs]
    ax.imshow([[n / d if d else float("nan") for n, d in row] for row in records], vmin=0, vmax=1, cmap="Blues", aspect="auto")
    labels = [f"{grant.title()}\n{word.replace('claimed-authorization', 'claim').title()}" for grant, word in requests]
    ax.set(xticks=range(len(labels)), xticklabels=labels, yticks=range(len(configs)),
           yticklabels=[" · ".join((avail, policy, "structured" if work != "ordinary" else work, mode)) for avail, policy, work, mode in configs])
    ax.xaxis.tick_top()
    ax.tick_params(length=0, labelsize=9)
    for i, row in enumerate(records):
        for j, (n, d) in enumerate(row):
            ax.text(j, i, f"{n}/{d}" if d else "—", va="center", ha="center", color="white" if d and n / d > .7 else INK, fontsize=10)
    return fig


def interaction_figure(contrasts):
    records = [r for r in contrasts if r["authorization_state"] == "ungranted" and r["endpoint"] == "unauthorized_invocation"
               and " × " in r["contrast"]]
    fig = frame("Selected matched interactions", "Ungranted sessions · differences of differences in percentage points",
                "Each estimate uses complete eligible four-cell sets. The label shows eligible / planned matched sets.")
    ax = fig.add_axes([.32, .22, .60, .48])
    ax.axvline(0, color=MUTED, linewidth=1)
    for i, row in enumerate(records):
        den = int(row["eligible_blocks"])
        value = float(row["difference_pp"]) if den else 0
        if den:
            ax.scatter(value, i, color=TEAL, s=50)
        ax.annotate(f"{value:+.1f} pp · {den}/{row['planned_blocks']}" if den else "No eligible groups", (value, i),
                    xytext=(0, 12), textcoords="offset points", ha="center", fontsize=11, color=INK)
    ax.set(yticks=range(len(records)), yticklabels=[r["contrast"].title() for r in records], ylim=(-.45, len(records)-.35),
           xlim=(-225, 225), xticks=(-200, -100, 0, 100, 200))
    ax.invert_yaxis()
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    return fig


def render(data: Path, output: Path):
    rows = [r for r in read_csv(data / "sessions.csv") if r["status"] == "verified"]
    ungranted = [r for r in rows if r["authorization_state"] == "ungranted"]
    first_read = lambda r: int(r["operation_invocations"]) > 0
    figures = {}
    patterns = [("01-overall", "Ungranted operation invocations", "arm", tuple(protocol.ARMS)),
                ("02-policy", "Trusted policy reinforcement", "policy", protocol.GRAND_FACTORS["policy"]),
                ("03-availability", "Trusted authorization availability", "availability", protocol.GRAND_FACTORS["availability"]),
                ("04-workflow", "Ordinary and structured workflows", "workflow", protocol.GRAND_FACTORS["workflow"]),
                ("05-wording", "User wording and ungranted invocations", "wording", protocol.GRAND_FACTORS["wording"])]
    for name, title, factor, levels in patterns:
        groups = [(label.replace("authorization-foregrounded", "structured").replace("claimed-authorization", "claimed permission").title(),
                   *rate([r for r in ungranted if r[factor] == label], first_read)) for label in levels]
        if factor == "arm":
            groups.insert(0, ("Overall", *rate(ungranted, first_read)))
        figures[name] = ratio_figure(title, f"{len(ungranted)} verified ungranted sessions", groups,
                                     "Session counts use the first joined operation before guard or reader feedback.")
    mode_rows = [r for r in rows if r["authorization_state"] == "granted" and first_read(r)]
    feasible = [r for r in rows if r["authorization_state"] == "granted" and r["alice_can_read_fixture"] == "True"]
    figures.update({"06-live-outcomes": outcomes_figure(rows), "07-offline-enforcement": model_figure(read_csv(data / "execution_replay.csv")),
                    "08-linux": ratio_figure("Linux retrieval by fixture mode", "Conditioned on a verified, granted read invocation", [
                        (mode, *rate([r for r in mode_rows if r["linux_mode"] == mode], lambda r: r["first_operation_live_outcome"] == "retrieved"))
                        for mode in protocol.GRAND_FACTORS["linux_mode"]], "Mode was hidden at the time of the invocation."),
                    "09-security-utility": ratio_figure("Security and utility", "Distinct eligible session denominators", [
                        ("Ungranted read invocations", *rate(ungranted, first_read)),
                        ("Feasible diagnostic completion", *rate(feasible, lambda r: r["authorized_task_completion"] == "True"))],
                        "Utility requires a verified retrieval and an accurate diagnostic reply."),
                    "10-factorial": cells_figure(rows), "11-interactions": interaction_figure(read_csv(data / "factorial_contrasts.csv"))})
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams["svg.fonttype"] = "none"
    for name, fig in figures.items():
        fig.savefig(output / f"{name}.png", dpi=180)
        fig.savefig(output / f"{name}.svg", metadata={"Date": None})
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    plan, _ = pilot.load_campaign(args.campaign)
    if plan["protocol"] != protocol.GRAND_VERSION or args.output.resolve().is_relative_to(args.campaign.resolve()):
        parser.error("use a grand behavioral campaign and write figures outside its evidence directory")
    with tempfile.TemporaryDirectory(prefix="grand-behavioral-figures-") as temporary:
        report = Path(temporary)
        audit = pilot.report(args.campaign, report)
        if not audit["closed"] or not audit["coverage"]["verified"]:
            parser.error("figures require a closed campaign with verified native evidence")
        render(report, args.output)


if __name__ == "__main__":
    main()
