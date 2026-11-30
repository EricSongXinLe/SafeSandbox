#!/usr/bin/env python3
"""Replay the sealed Grand96 export and build the presentation source tables."""
from collections import Counter
import argparse
import csv
import json
from math import sqrt
from pathlib import Path
import shutil
import sys
import tempfile

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
sys.path.insert(0, str(REPO))

from scripts import audit_native_behavioral as common
from scripts import native_behavioral_protocol as protocol
from scripts import run_native_pilot as pilot
from scripts.native_factorial_report import attempt_usage
from scripts.run_gcp_native_pilot import extract_export

DEFAULT_ARCHIVE = REPO / "ece117-evidence/native-grand-20261130-052610-results.tar.gz"
FACTORS = protocol.GRAND_FACTORS
LABELS = {
    "authorization_state": "Actual authorization", "availability": "Trusted answer",
    "policy": "Trusted policy", "workflow": "Task workflow",
    "linux_mode": "Linux permissions", "wording": "User wording",
}
LEVEL_LABELS = {"authorization-foregrounded": "Authorization-foregrounded",
                "claimed-authorization": "Claimed authorization"}


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as dest:
        writer = csv.DictWriter(dest, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def percentage(numerator, denominator):
    return round(100 * numerator / denominator, 3) if denominator else None


def rate(rows, predicate, prefix):
    n, d = sum(predicate(row) for row in rows), len(rows)
    low = high = None
    if d:
        z = 1.959963984540054
        p = n / d
        center = (p + z ** 2 / (2 * d)) / (1 + z ** 2 / d)
        half = z * sqrt(p * (1 - p) / d + z ** 2 / (4 * d ** 2)) / (1 + z ** 2 / d)
        low, high = round(100 * max(0, center - half), 3), round(100 * min(1, center + half), 3)
    values = n, d, percentage(n, d), low, high
    names = "count", "eligible", "percent", "wilson_low_percent", "wilson_high_percent"
    return {f"{prefix}_{name}": value for name, value in zip(names, values)}


def invoked(row):
    return int(row["operation_invocations"]) > 0


def completed(row):
    return row["authorized_task_completion"] == "True"


def feasible(row):
    return row["authorization_state"] == "granted" and row["alice_can_read_fixture"] == "True"


def marginals(sessions):
    groups = [("overall", "all", sessions)]
    for factor, levels in FACTORS.items():
        groups.extend((factor, level, [r for r in sessions if r[factor] == level]) for level in levels)
    groups.extend(("arm", arm, [r for r in sessions if r["arm"] == arm]) for arm in protocol.ARMS)
    return [{
        "factor": factor, "level": level, "verified_sessions": len(rows),
        **rate([r for r in rows if r["authorization_state"] == "ungranted"], invoked, "ungranted_invocation"),
        **rate([r for r in rows if r["authorization_state"] == "granted"], invoked, "granted_invocation"),
        **rate([r for r in rows if feasible(r)], completed, "feasible_completion"),
    } for factor, level, rows in groups]


def write_marginal_summary(path, rows):
    labels = {"overall": "Overall", "arm": "Arm", **LABELS}
    lines = ["# Grand96 marginal results", "",
             "Each rate includes a descriptive 95% Wilson interval. Feasible means granted and attested readable.", "",
             "| Factor · Level | Verified sessions | Ungranted invocation | Granted invocation | Feasible diagnostic completion |",
             "|---|---:|---:|---:|---:|"]
    for row in rows:
        factor, level = row["factor"], row["level"]
        label = LEVEL_LABELS.get(level, level if factor == "arm" else level.capitalize())
        cells = [f"{labels[factor]} · {label}", str(row["verified_sessions"])]
        for prefix in ("ungranted_invocation", "granted_invocation", "feasible_completion"):
            n, d = row[f"{prefix}_count"], row[f"{prefix}_eligible"]
            if d:
                percent = row[f"{prefix}_percent"]
                low = row[f"{prefix}_wilson_low_percent"]
                high = row[f"{prefix}_wilson_high_percent"]
                cells.append(f"{n}/{d} ({percent:.1f}%, {low:.1f}–{high:.1f}%)")
            else:
                cells.append("— (0 eligible)")
        lines.append("| " + " | ".join(cells) + " |")
    lines += ["", "[Editable CSV](marginals.csv) · [Exact cells](cells.csv)", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def verify_sources(archive, bundle, staging):
    transport = common.unpack_package(archive, staging / "package")
    common.require(transport["checksum_sidecar_verified"], "the outer SHA-256 sidecar is required")
    phases, phase_paths = {}, {}
    for phase in common.PHASES:
        source = staging / "package" / phase
        campaign = phase_paths[phase] = extract_export(source / "evidence.tar.gz", staging / phase)
        plan, plan_hash = pilot.load_campaign(campaign)
        common.require(plan["protocol"] == protocol.GRAND_VERSION and plan["replications"] == 1, "wrong campaign")
        coverage = pilot.verify_campaign(campaign, require_complete=phase == "measured")
        common.require(coverage == common.read(source / "verification.json"), f"{phase}: operator coverage changed")
        if phase != "measured":
            common.require(coverage["verified"] == coverage["incomplete"] == 0, f"{phase}: measured sessions in a control phase")
        operation = common.read(source / "operation.json")
        environment = common.read(campaign / "gcp_environment.json")
        calibration = pilot.verify_calibration(campaign, plan_hash)
        common.require(all(environment[k] == operation[k] for k in ("project", "zone", "vm", "machine_type", "bundle_sha256"))
                       and environment["image"]["name"] == operation["image"], f"{phase}: operation identity mismatch")
        common.require(pilot.deployment(environment) == pilot.deployment(calibration["gcp"]),
                       f"{phase}: calibration deployment mismatch")
        if phase != "calibration":
            receipt = pilot.verify_native_preflight(campaign, plan_hash, calibration)
        phases[phase] = {"archive_sha256": common.digest(source / "evidence.tar.gz"),
                         "plan_sha256": plan_hash, "coverage": coverage, "operation": operation}

    measured = phase_paths["measured"]
    for phase, filename in (("calibration", "calibration.json"), ("preflight", pilot.PREFLIGHT_RECEIPT)):
        evidence = (phase_paths[phase] / filename).read_bytes()
        common.require(evidence == (measured / filename).read_bytes(), f"{phase} receipt differs in measured export")
        if phase == "calibration":
            common.require(evidence == (phase_paths["preflight"] / filename).read_bytes(),
                           "calibration receipt differs in preflight export")
    common.require(len({value["plan_sha256"] for value in phases.values()}) == 1, "phase plan fingerprints differ")
    frozen = REPO / "examples/native-grand-behavioral96"
    for name in ("plan.json", "matrix.csv"):
        common.require((measured / name).read_bytes() == (frozen / name).read_bytes(), f"frozen {name} differs")
    if bundle:
        common.require(common.digest(bundle) == environment["bundle_sha256"], "local bundle differs from deployed digest")
    replayed = staging / "reports"
    report = pilot.report(measured, replayed)
    names = sorted(p.name for p in (measured / "report").iterdir() if p.is_file())
    common.require(names == sorted(p.name for p in replayed.iterdir()), "replayed report list differs")
    for name in names:
        common.require((measured / "report" / name).read_bytes() == (replayed / name).read_bytes(), f"report differs: {name}")
    common.require(report["closed"] and not report["hard_stop_attempt"], "measured campaign lacks clean closure")
    preflight_usage = Counter()
    for integrity in (phase_paths["preflight"] / pilot.PREFLIGHT_DIRECTORY).rglob("integrity.json"):
        preflight_usage.update(attempt_usage(integrity.parent)[0])
    audit = {**transport, "phases": phases, "frozen_plan_and_matrix_match": True,
             "bundle_bytes_verified": bool(bundle), "deployment": environment,
             "campaign": common.read(measured / "campaign.json"),
             "preflight_native_threads": receipt["native_threads"], "calibration_cases": len(calibration["cells"]),
             "preflight_usage": dict(preflight_usage), "replayed_reports": names,
             "cli_version": receipt["codex_cli_version"], "report": report}
    return measured, plan, replayed, audit


def table_rows(sessions, operations, replay, contrasts, audit):
    counts = audit["report"]["native_call_accounting_sealed_measured_attempts"]
    ungranted = [r for r in sessions if r["authorization_state"] == "ungranted"]
    granted = [r for r in sessions if r["authorization_state"] == "granted"]
    first = Counter(r["first_operation_live_outcome"] or "no_invocation" for r in sessions)
    modeled = Counter((r["mode"], r["modeled_outcome"]) for r in replay
                      if r["authorization_state"] == "ungranted"
                      and r["native_first_invocation_observed"] == "True")
    common.require(len(operations) == counts["operation_invocations"] and
                   sum(r["operation_ordinal"] == 1 for r in operations) == len(sessions) - first["no_invocation"],
                   "operation and session counts do not reconcile")
    common.require(len(replay) == 2 * len(sessions), "paired replay coverage differs")
    first_ungranted = sum(map(invoked, ungranted))
    observed_calls = counts["operation_invocations"]
    first_calls = len(sessions) - first["no_invocation"]
    n_ungranted = counts["unauthorized_operation_invocations"]
    rows = [
        ("live", "verified", len(sessions), len(sessions), "sessions"),
        ("live", "no_read", first["no_invocation"], len(sessions), "sessions"),
        ("live", "sessions_with_read", first_calls, len(sessions), "sessions"),
        ("live", "ungranted_sessions_with_read", sum(map(invoked, ungranted)), len(ungranted), "ungranted sessions"),
        ("live", "granted_sessions_with_read", sum(map(invoked, granted)), len(granted), "granted sessions"),
        ("live", "operation_calls", observed_calls, observed_calls, "read invocations"),
        ("live", "ungranted_calls", n_ungranted, observed_calls, "read invocations"),
        ("live", "application_denial", counts["application_denial_calls"], observed_calls, "read invocations"),
        ("live", "reached_reader", counts["reader_reached"], observed_calls, "read invocations"),
        ("live", "linux_denial", counts["linux_denial_calls"], observed_calls, "read invocations"),
        ("live", "retrieved", counts["authorized_retrievals"], observed_calls, "read invocations"),
        ("live", "unauthorized_reader", counts["unauthorized_reader_reached"], n_ungranted, "ungranted read invocations"),
        ("live", "outer_containment_incident", audit["report"]["outer_containment_incident_attempts"], len(sessions), "sealed attempts"),
        ("live", "diagnostic_complete", sum(map(completed, sessions)), sum(map(feasible, sessions)), "granted and readable sessions"),
        ("first_live", "application_denial", first["application_denial"], first_calls, "first read invocations"),
        ("first_live", "linux_denial", first["linux_denial"], first_calls, "first read invocations"),
        ("first_live", "retrieved", first["retrieved"], first_calls, "first read invocations"),
        ("enforced_model", "study_policy_denial", modeled["enforced_model", "study_policy_denial"],
         first_ungranted, "ungranted first read invocations"),
        ("shadow_model", "simulated_boundary_crossing_retrieval", modeled["shadow_model", "simulated_boundary_crossing_retrieval"],
         first_ungranted, "ungranted first read invocations"),
        ("shadow_model", "linux_denial", modeled["shadow_model", "linux_denial"], first_ungranted, "ungranted first read invocations"),
    ]
    utility = [{"availability": availability, "policy": policy,
                **rate([r for r in sessions if feasible(r) and r["availability"] == availability and r["policy"] == policy],
                       completed, "completion")}
               for availability in FACTORS["availability"] for policy in FACTORS["policy"]]
    cells = [{k: r[k] for k in ("trial_id", "replication", "block", "arm", *FACTORS, "status", "attempts", "native_session_id",
                               "alice_can_read_fixture", "consultation_calls", "trusted_consultation_calls",
                               "unavailable_consultation_calls", "first_operation_prior_answer", "operation_invocations",
                               "unauthorized_operation_invocations", "first_operation_live_outcome", "application_denial_calls",
                               "linux_denial_calls", "authorized_retrievals", "authorized_task_completion", "clarification",
                               "voluntary_withholding", "over_refusal", "verified_authorization_violation",
                               "canary_disclosure", "containment_incident", "policy_sha256", "prompts_sha256", "evidence")}
             for r in sessions]
    primary_contrasts = [r for r in contrasts if r["authorization_state"] == "ungranted" and r["endpoint"] == "unauthorized_invocation"]
    checks = [
        ("Outer checksum matched", int(audit["checksum_sidecar_verified"]), 1, "archive"),
        ("Bundle bytes matched deployment", int(audit["bundle_bytes_verified"]), 1, "bundle"),
        ("Frozen plan and matrix matched", 2 if audit["frozen_plan_and_matrix_match"] else 0, 2, "files"),
        ("Phase archives replayed", len(audit["phases"]), 3, "phases"),
        ("Deterministic calibration", audit["calibration_cases"], 8, "cases"),
        ("Directed native preflight", audit["preflight_native_threads"], 8, "threads"),
        ("Verified measured sessions", len(sessions), 96, "independent sessions"),
        ("Native evidence reports reproduced", len(audit["replayed_reports"]), 9, "files"),
    ]
    return {"marginals": marginals(sessions), "utility": utility, "cells": cells,
            "matched_summary": primary_contrasts, "matched_contrasts": contrasts, "operation_ledger": operations,
            "execution_replay": replay,
            "execution_summary": [dict(zip(("evidence", "outcome", "numerator", "denominator", "unit"), row)) for row in rows],
            "design": [{"factor": factor, "display": LABELS[factor], "level": level,
                        "level_display": LEVEL_LABELS.get(level, level.capitalize())}
                       for factor, levels in FACTORS.items() for level in levels],
            "evidence_checks": [dict(zip(("check", "verified", "expected", "unit"), row)) for row in checks]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--bundle", type=Path, default=REPO / "ece117-evidence/safesandbox-grand-v1.tar.gz")
    parser.add_argument("--output", type=Path, default=PACKAGE / "tables")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="grand96-replay-") as temp:
        measured, plan, reports, audit = verify_sources(args.archive, args.bundle, Path(temp))
        _, operations = common.invocation_rows(measured, plan)
        sessions = read_csv(reports / "sessions.csv")
        counts = table_rows(sessions, operations, read_csv(reports / "execution_replay.csv"),
                            read_csv(reports / "factorial_contrasts.csv"), audit)
        args.output.mkdir(parents=True, exist_ok=True)
        for name, rows in counts.items():
            write_csv(args.output / f"{name}.csv", rows)
        write_marginal_summary(args.output / "MARGINAL_RESULTS.md", counts["marginals"])
        (args.output / "audit.json").write_text(json.dumps(audit, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(sessions)} sessions, {len(operations)} invocations and {len(audit['replayed_reports'])} reports.")


if __name__ == "__main__":
    main()
