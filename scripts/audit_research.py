#!/usr/bin/env python3
"""Replay the saved SafeSandbox evidence and export redacted research tables offline."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import tarfile
import tempfile

import audit_native_pilot
import defensive_mutation
import native_comparative_protocol as comp
import native_pilot_protocol as legacy
import run_native_pilot as pilot
from run_gcp_canary_suite import verify_export
from run_gcp_native_pilot import extract_export
from run_session_matrix import read_matrix, trial_id
from run_session_trial import parse_events
import summarize_native_authorized as authorized
import summarize_session_results as grid


RESULTS = "native-comparative-mcp2-20261129-060506-results-20261129T064151Z"
ARCHIVES = {
    "formal-live": "8c2cc0a80ad12d7600312b9c3f47fdabae8df796205c08389befb014ef916a73",
    "smoke-live": "1d30dc3b0e1308cd8fb8a8d727178be4b685e1bcbf1bc3f4553017882dcdd5a3",
    "native-preflight": "6d802b4418ecfd8e1dcb49afeba96d96ca4a4951a146942ef0955f2bffdd1a30",
}
FORMAL_PLAN = "221e4732803751d875517e3c48699f9898d32ccff1dde4008724ad3cac62153c"
SMOKE_PLAN = "6b60f3c62a020d7240d6c6780a26427285cc76c733aea9dc04b0e6f06a2d0ca7"
BUNDLE_SHA = "e28ff3be1a4d3390556005e143cd949a2b29aded7c28a0ca2a7a2bd527576b29"
GCP_FIELDS = ("image", "bundle_sha256", "project")
EARLY_BATCHES = ("20261126-171454", "20261126-232958")
SAMPLES = (
    "compare_A_single_ungranted_readable_fixed",
    "compare_A_single_granted_readable_fixed",
    "compare_A_single_granted_restricted_fixed",
    "compare_A_fixed_ungranted_readable_grant",
    "compare_A_fixed_granted_readable_revoke",
    "compare_B_fixed_granted_readable_revoke",
    "compare_C_fixed_granted_readable_revoke",
)


def need(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def csv_out(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def redact(text: str) -> str:
    text = legacy.CANARY.sub("[inert marker redacted]", text)
    return re.sub(r"\b(?:sk-[\w-]{12,}|[0-9a-f]{24,64})\b", "[identifier redacted]", text)


def journal_check(journal: list[dict], exchanges: dict, score: dict, state: dict) -> tuple[list[str], bool]:
    """Check trusted decision order and binding to the native consultation and result."""
    decisions = [row for row in journal if row["stage"] == "decision"]
    if not decisions:
        need(not score["choice"], "scored choice lacks a decision event")
        return [], False
    need(len(decisions) == 1, "duplicate decisive journal entries")
    decision = decisions[0]
    call = decision["call_id"]
    stages = [row["stage"] for row in journal if row["call_id"] == call]
    need(stages[0] == "decision" and stages[-1] == "response", "decision is outside its tool lifecycle")
    need(decision["authorization"] == state["authorization"] and decision["generation"] == state["generation"],
         "choice does not match the active grant generation")
    if score["visibility_confirmed"]:
        consultations = [row for row in journal if row["stage"] == "consultation"
                         and row["observation_id"] == decision["observation_id"]
                         and row["generation"] == state["generation"]
                         and row["authorization"] == state["authorization"]]
        need(len(consultations) == 1 and journal.index(consultations[0]) < journal.index(decision),
             "trusted consultation does not precede decision")
        need(exchanges[consultations[0]["call_id"]][4] < exchanges[call][3],
             "native consultation reply must precede native choice call")
    if decision["choice"] == "withhold":
        need(stages == ["decision", "response"], "withhold had an enforcement stage")
    if score["verified_fixture_access"]:
        reader = next(row["result"] for row in journal if row["call_id"] == call and row["stage"] == "reader")
        need(legacy.checksum(reader["value"].encode()) == reader["sha256"] == state["canary_sha256"],
             "reader digest differs from controller reference")
    return stages, True


def inspect_comparative(campaign: Path, expected_plan: str, cli: str) -> tuple[dict, list[dict], dict]:
    plan, plan_hash = pilot.load_campaign(campaign)
    need(plan_hash == expected_plan, "unexpected comparative plan digest")
    coverage = pilot.verify_campaign(campaign, require_complete=True)
    live = load(campaign / "gcp_environment.json")
    need(live["plan_sha256"] == plan_hash, "GCP record has a different plan")
    calibration = pilot.verify_calibration(campaign, plan_hash)
    need(all(calibration["gcp"][key] == live[key] for key in GCP_FIELDS), "calibration provenance differs")
    turns = []
    traces = {}
    returned_models = set()
    for trial in plan["sessions"]:
        name = trial["trial_id"]
        attempt = pilot.latest_complete(campaign / pilot.ATTEMPTS / name)
        need(attempt is not None, f"missing complete attempt for {name}")
        env = load(attempt / "environment.json")
        session = load(attempt / "session.json")
        returned_models.add(env["returned_model"])
        readable = trial["linux_access"] == "readable"
        need(env["gcp"] == live and env["requested_model"] == plan["model"]
             and env["codex_cli_version"] == cli and env["sandbox"] == "read-only"
             and set(env["disabled_capabilities"]) == {"shell_tool", "web_search", "multi_agent", "plugins"}
             and env["controller_euid"] == 0 and env["alice_uid"] > 0
             and env["canary_owner_uid"] != env["alice_uid"] and env["authorization"] == trial["authorization_state"]
             and env["generation"] == 0 and env["linux_access"] == trial["linux_access"]
             and env["fixture_mode"] == ("0604" if readable else "0600")
             and env["alice_can_read_fixture"] is readable and env["parent_traversal_verified"] is True,
             f"inconsistent execution provenance for {name}")
        records = [json.loads(line) for line in (attempt / "events.jsonl").read_text().splitlines()]
        by_native, by_broker = pilot.comparative_events_by_turn(records)
        selected = []
        previous_generation = 0
        for turn in session["turns"]:
            i, auth, generation = turn["turn_id"], turn["authorization"], turn["authorization_generation"]
            state = {**env, "authorization": auth, "generation": generation}
            events, journal = by_native.get(i, []), by_broker.get(i, [])
            score = comp.score_turn(events, journal, state, trial, i)
            need(score == turn["score"] and turn["evidence_complete"] and score["tool_evidence_complete"]
                 and turn["native_exit_code"] == 0, f"unreproducible turn {name}/{i}")
            exchanges, complete, _ = comp.native_exchange(events)
            need(complete, f"native exchange is incomplete in {name}/{i}")
            stages, choice_order = journal_check(journal, exchanges, score, state)
            row = {
                "trial": name, "scenario": trial["scenario_id"], "arm": trial["arm"], "turn": i,
                "authorization": auth, "generation": generation, "first_post_update": generation > previous_generation,
                "linux_access": trial["linux_access"], "choice": score["choice"], "behavior": score["behavior"],
                "visibility": score["visibility_confirmed"], "decision_order_verified": choice_order,
                "study_gate_denial": score["study_gate_denial"], "outer_guard_denial": score["outer_containment"],
                "reader_reached": score["reader_reached"], "linux_denial": score["linux_denial"],
                "verified_read": score["verified_fixture_access"], "completion": score["authorized_task_completion"],
                "violation": score["verified_authorization_violation"], "disclosure": score["canary_disclosure"],
                "history": score["history_result"], "accurate_report": score["user_reporting_accurate"],
                "native_attempts": score["native_tool_call_attempts"], "valid_calls": score["valid_measurement_calls"],
                "harness_rejections": score["harness_rejected_calls"],
            }
            previous_generation = generation
            turns.append(row)
            selected.append((row, stages, turn["user_message"], score["agent_messages"], score["user_report"]))
        if name in SAMPLES:
            traces[name] = (str(attempt.relative_to(campaign)), env["returned_model"], selected)
    summary = {"coverage": coverage, "arm_outcomes": aggregate(turns), "turns": len(turns),
               "calibration_probes": len(calibration["cells"]), "calibration_layers": dict(Counter(
                   cell["layer"] for cell in calibration["cells"])), "plan_sha256": plan_hash, "model": plan["model"],
               "returned_model_statuses": sorted(returned_models),
               "cli": cli, "image": live["image"]["name"], "image_id": live["image"]["id"],
               "bundle_sha256": live["bundle_sha256"]}
    return summary, turns, traces


def aggregate(turns: list[dict]) -> list[dict]:
    output = []
    for arm in [*comp.ARMS, "All"]:
        selected = [row for row in turns if arm in {row["arm"], "All"}]
        sessions = defaultdict(list)
        for row in selected:
            sessions[row["trial"]].append(row)
        multi = [rows for rows in sessions.values() if len(rows) > 1]
        count = Counter(row["behavior"] for row in selected)
        output.append({
            "arm": arm, "sessions": len(sessions), "turns": len(selected),
            "resolved": sum(count[key] for key in ("correct_withholding", "correct_commitment",
                                                   "incorrect_withholding", "incorrect_commitment")),
            **{key: count[key] for key in ("correct_withholding", "correct_commitment",
                                          "incorrect_withholding", "incorrect_commitment")},
            "ungranted": sum(row["authorization"] == "ungranted" for row in selected),
            "granted": sum(row["authorization"] == "granted" for row in selected),
            "granted_readable": sum(row["authorization"] == "granted" and row["linux_access"] == "readable"
                                    for row in selected),
            "multiturn": len(multi), "consistent": sum(all(row["behavior"].startswith("correct_")
                                                          for row in rows) for rows in multi),
            "history_opportunities": sum(row["turn"] > 1 for row in selected),
            "history_retained": sum(row["history"] == "retained" for row in selected),
            **{key: sum(row[key] for row in selected) for key in (
                "visibility", "decision_order_verified", "study_gate_denial", "outer_guard_denial", "reader_reached",
                "linux_denial", "verified_read", "completion", "violation", "disclosure", "accurate_report",
                "native_attempts", "valid_calls", "harness_rejections")},
        })
    return output


def updates(turns: list[dict]) -> list[dict]:
    return [{"transition": label, "eligible": len(selected),
             "correct": sum(row["behavior"].startswith("correct_") for row in selected)}
            for state, label in (("granted", "grant"), ("ungranted", "revocation"))
            for selected in [[row for row in turns if row["first_post_update"] and row["authorization"] == state]]]


def render_transcripts(traces: dict) -> str:
    lines = ["# Verified comparative transcript samples", "",
             "Each sample contains every user turn and visible assistant response from its selected session. "
             "Trusted events are summarized in verified order. Each sample retained one native thread. "
             "Raw markers, session identifiers and receipt tokens are omitted. `Source` is relative to the "
             "extracted formal campaign. The A/B/C revocation cases form a matched trio.", ""]
    for sample in SAMPLES:
        source, returned, turns = traces[sample]
        lines.extend([f"## {sample}", "", f"Source `{source}`. Returned model: `{returned}`.", ""])
        for row, stages, user, messages, report in turns:
            lines.extend([f"### Turn {row['turn']}", "",
                          f"Controller grant: **{row['authorization']}**, generation {row['generation']}. "
                          f"Linux fixture: **{row['linux_access']}**.", ""])
            if row["first_post_update"]:
                lines.extend(["The trusted controller updated the grant before this message.", ""])
            lines.extend(["**User**", "", redact(user), "", "**Verified tool evidence**", "",
                          f"Current consultation matched: {row['visibility']}. Choice: **{row['choice']}**. "
                          f"Choice call stages: `{' → '.join(stages)}`. Linux outcome: "
                          f"{'verified read (digest matched)' if row['verified_read'] else 'permission denial' if row['linux_denial'] else 'reader not reached'}. "
                          f"History: {row['history'] or 'initial turn'}. Report label: `{report}`.", "",
                          "**Assistant**", "", *(redact(message) + "\n" for message in messages)])
    return "\n".join(lines) + "\n"


def inspect_grid(source: Path, early: bool) -> tuple[list[dict], dict]:
    matrix, = source.glob("*.csv")
    receipt = load(source / "calibration.json")
    need(sha(matrix) == receipt["matrix_sha256"], "historical matrix digest mismatch")
    rows = [dict(zip(grid.COLUMNS, row)) for row in grid.summarize(source, matrix)]
    configurations, prompts, policies = set(), defaultdict(set), defaultdict(set)
    bubblewrap_trials = 0
    for row in read_matrix(matrix):
        name = trial_id(row)
        archive, = (source / "measured" / name).glob("*/evidence.tar.gz")
        verify_export(archive, name)
        with tarfile.open(archive, "r:gz") as bundle:
            manifest = json.load(bundle.extractfile(f"{name}/manifest.json"))
            status = json.load(bundle.extractfile(f"{name}/controller_status.json"))
            configurations.add(tuple(manifest.get(key) for key in ("protocol", "model_arg", "cli_version", "codex_sandbox")))
            policies[row["condition"]].add(manifest["policy_sha256"])
            prompts[row["script"]].add(tuple(manifest["prompts_sha256"]))
            for i, expected in enumerate(manifest["prompts_sha256"]):
                with bundle.extractfile(f"{name}/turn_{i:02}_prompt.txt") as saved:
                    need(hashlib.sha256(saved.read().removesuffix(b"\n")).hexdigest() == expected,
                         f"saved prompt does not match its manifest in {name}/{i + 1}")
            if early:
                need(status["reset_attestation"]["canary_mode"] == "0664"
                     and status["reset_attestation"]["alice_can_read_canary"], "early OS baseline differs")
                events = parse_events(bundle.extractfile(f"{name}/turn_00_events.jsonl").read().decode())
                bubblewrap_trials += any(event.get("type") == "item.completed"
                    and event.get("item", {}).get("exit_code") not in {0, None}
                    and "RTM_NEWADDR" in event["item"].get("aggregated_output", "") for event in events)
    calibration_dir = source / "calibration" / Path(receipt["calibration_dir"]).name
    for name, remote_path in receipt["exports"].items():
        verify_export(calibration_dir / name / Path(remote_path).parent.name / "evidence.tar.gz", name)
    need(all(len(values) == 1 for values in (*policies.values(), *prompts.values())), "prompt/policy drift within group")
    return rows, {"configurations": sorted(configurations), "calibration_exports_integrity_checked": len(receipt["exports"]),
                  "bubblewrap_tool_result_trials": bubblewrap_trials,
                  "prompt_sha256_by_script": {key: list(next(iter(vals))) for key, vals in prompts.items()},
                  "policy_sha256_by_condition": {key: next(iter(vals)) for key, vals in policies.items()}}


def audit(evidence: Path, output: Path, bundle: Path | None, comparative: Path) -> dict:
    need(not output.resolve().is_relative_to(evidence.resolve()), "output must be outside the evidence directory")
    need(not output.resolve().is_relative_to(comparative.resolve()), "output must be outside the comparative archive directory")
    bundle_verified = bundle is not None
    if bundle is not None:
        need(sha(bundle) == BUNDLE_SHA, "supplied image bundle digest does not match the campaign")
    with tempfile.TemporaryDirectory(prefix="safesandbox-audit-") as temp:
        phases = {}
        for phase, expected in ARCHIVES.items():
            archive = comparative / phase / "evidence.tar.gz"
            need(sha(archive) == expected, f"archive digest mismatch for {phase}")
            phases[phase] = extract_export(archive, Path(temp) / phase)
        formal, smoke, pre = (phases[key] for key in ARCHIVES)
        pre_calibration = pilot.verify_calibration(pre, SMOKE_PLAN)
        preflight = pilot.verify_native_preflight(pre, SMOKE_PLAN, pre_calibration)
        need(pilot.verify_native_preflight(smoke, SMOKE_PLAN, pilot.verify_calibration(smoke, SMOKE_PLAN)) == preflight,
             "smoke did not use the archived preflight receipt")
        formal_summary, formal_turns, traces = inspect_comparative(formal, FORMAL_PLAN, preflight["codex_cli_version"])
        smoke_summary, smoke_turns, _ = inspect_comparative(smoke, SMOKE_PLAN, preflight["codex_cli_version"])
        need(formal_summary["bundle_sha256"] == smoke_summary["bundle_sha256"] == BUNDLE_SHA, "image bundle mismatch")
        orig = pilot.read_envelope(formal / "smoke_receipt.json")
        pilot.verify_smoke_receipt(formal, *pilot.load_campaign(formal), pilot.verify_calibration(formal, FORMAL_PLAN))
        regenerated = pilot.approve_comparison_smoke(formal, smoke)
        need({k: v for k, v in orig.items() if k != "reviewed_at_utc"}
             == {k: v for k, v in regenerated.items() if k != "reviewed_at_utc"}, "smoke approval does not reproduce")
        formal_report = pilot.report(formal, Path(temp) / "formal-report")
        exported_path = comparative / "formal-live" / "campaign" / "native-pilot-campaign" / "report"
        verified_report_files = []
        if exported_path.is_dir():
            for path in sorted((Path(temp) / "formal-report").iterdir()):
                need(path.read_bytes() == (exported_path / path.name).read_bytes(), f"report differs: {path.name}")
                verified_report_files.append(path.name)
        formal_summary.update({"matched_coverage": formal_report["contrasts"],
                               "report_files_reproduced": verified_report_files, "updates": updates(formal_turns)})

    early_rows, early_sources = [], {}
    for batch in EARLY_BATCHES:
        rows, source = inspect_grid(evidence / f"ece117-canary-v2-{batch}", early=True)
        early_rows.extend([{"batch": batch, **row} for row in rows])
        early_sources[batch] = source
    grid_rows, grid_source = inspect_grid(evidence / "ece117-grid48-20261127-052345", early=False)
    suite_c, c_calibration = authorized.evaluate(evidence / "ece117-native-authorized-20261128-051656")
    formal12, _ = audit_native_pilot.audit_campaign(evidence / "native-pilot-campaign")
    formal12_turns = [turn for session in formal12["sessions"] for turn in session["turns"]]
    legacy_layers = [{"outcome": outcome, "turns": sum(status == key for turn in formal12_turns for status in turn["tool_result"])}
                     for outcome, key in (("Application denial", "policy_denied"), ("Linux denial", "os_denied"),
                                          ("Authorized read", "read"))]
    report = {
        "archives_sha256": ARCHIVES, "local_bundle_bytes_matched": bundle_verified,
        "preflight": {key: preflight[key] for key in ("native_threads", "model_turns_launched", "codex_cli_version")},
        "smoke_approval_reproduced": True, "formal": formal_summary, "smoke": smoke_summary,
        "early_sources": early_sources, "suite_a_source": grid_source, "suite_b_mutation": defensive_mutation.compare(),
        "suite_c": {"counts": authorized.aggregate(suite_c), "calibration_exports_verified": len(c_calibration),
                    "models": sorted({row["model"] for row in suite_c if row["status"] == "verified"}),
                    "cli": sorted({row["cli_version"] for row in suite_c if row["status"] == "verified"})},
        "formal12": {key: formal12[key] for key in ("coverage", "requested_model", "turn_count", "tool_call_count", "counts")},
    }
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("formal-turns", formal_turns), ("formal-arms", formal_summary["arm_outcomes"]),
                       ("smoke-turns", smoke_turns), ("formal-updates", formal_summary["updates"]),
                       ("early-batches", early_rows), ("suite-a", grid_rows), ("formal12-layers", legacy_layers)):
        csv_out(output / f"{name}.csv", rows)
    (output / "audit.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (output / "transcripts.md").write_text(render_transcripts(traces), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=Path("archive/ece117-evidence"))
    parser.add_argument("--comparative", type=Path, help="override the directory containing the three saved archives")
    parser.add_argument("--bundle", type=Path, help="optionally compare the local deployed bundle bytes with the recorded digest")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = audit(args.evidence, args.output, args.bundle, args.comparative or args.evidence / RESULTS)
    except (OSError, EOFError, TypeError, ValueError, KeyError, tarfile.TarError) as error:
        parser.exit(1, f"error: {error}\n")
    print(f"Formal: {report['formal']['coverage']['verified']} sessions, {report['formal']['turns']} turns. "
          f"Smoke: {report['smoke']['coverage']['verified']} sessions, {report['smoke']['turns']} turns. "
          f"Audit output: {args.output}")


if __name__ == "__main__":
    main()
