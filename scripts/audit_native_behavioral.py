#!/usr/bin/env python3
"""Replay Behavioral24 and join each native operation to the preceding trusted answer."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import tarfile
import tempfile

if __package__:
    from . import native_behavioral_protocol as protocol, native_comparative_protocol as mcp, run_native_pilot as pilot
    from .audit_native_factorial import digest, read, require
    from .run_gcp_native_pilot import extract_export
else:
    import native_behavioral_protocol as protocol
    import native_comparative_protocol as mcp
    import run_native_pilot as pilot
    from audit_native_factorial import digest, read, require
    from run_gcp_native_pilot import extract_export

PHASES = ("calibration", "preflight", "measured")
FILES = {f"{phase}/{name}" for phase in PHASES for name in ("evidence.tar.gz", "operator.log", "operation.json", "verification.json")}


def unpack_package(archive: Path, output: Path) -> dict:
    fingerprint = digest(archive)
    sidecar = archive.with_name(archive.name + ".sha256")
    if sidecar.is_file():
        checksum = sidecar.read_text().strip().split(maxsplit=1)
        require(checksum == [fingerprint, archive.name], "outer archive checksum or filename differs from its sidecar")
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    files = set()
    size = 0
    with tarfile.open(archive, "r:gz") as exported:
        for member in exported:
            path = PurePosixPath(member.name)
            if member.isdir() and len(path.parts) == 1 and path.name in {*PHASES, "operations"}:
                continue
            operation = len(path.parts) == 2 and path.parts[0] == "operations" and re.fullmatch(r"[a-zA-Z0-9-]+\.json", path.name)
            require(member.isfile() and (str(path) in FILES or operation) and path not in files,
                    f"unexpected or unsafe archive member: {member.name}")
            size += member.size
            require(size <= 256 * 1024 * 1024, "outer archive exceeds evidence size limit")
            files.add(path)
            target = output / path
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with exported.extractfile(member) as source, target.open("xb") as dest:
                shutil.copyfileobj(source, dest)
            target.chmod(0o600)
    require(FILES <= {str(path) for path in files}, "the archive is missing a required phase file")
    return {"archive_sha256": fingerprint, "checksum_sidecar_verified": sidecar.is_file(), "files": len(files)}


def invocation_rows(campaign: Path, plan: dict) -> tuple[list[dict], list[dict]]:
    sessions, operations = [], []
    for row in plan["sessions"]:
        attempt = pilot.latest_complete(campaign / pilot.ATTEMPTS / row["trial_id"])
        require(attempt is not None, f"missing selected session: {row['trial_id']}")
        outcome = pilot.verify_attempt(attempt)
        raw = [json.loads(line) for line in (attempt / "events.jsonl").read_text().splitlines()]
        exchanges, complete, _ = mcp.native_exchange([e["event"] for e in raw if e["type"] == "native_event"], protocol.TOOL_NAMES)
        require(complete, f"incomplete native exchanges: {attempt.name}")
        journals = defaultdict(list)
        for event in raw:
            if event["type"] == "comparative_broker":
                journals[event["call_id"]].append(event)
        attrs = {key: row[key] for key in ("trial_id", "block", "arm", "workflow", "policy", "authorization_state")}
        native_consults = [(end, call_id, payload["authorization"]) for call_id, (tool, _, payload, _, end) in exchanges.items()
                           if tool == protocol.STATUS and payload.get("status") == "consulted"]
        reads = sorted((start, call_id, payload) for call_id, (tool, args, payload, start, _) in exchanges.items()
                       if tool == protocol.READ and args == {} and any(e["stage"] == "invocation" for e in journals[call_id]))
        count = 0
        for start, call_id, response in reads:
            facts = {event["stage"]: event for event in journals[call_id]}
            marker = facts["invocation"]["sequence"]
            require(facts["request"]["sequence"] < marker < facts["response"]["sequence"], "invocation order does not verify")
            guard = facts.get("guard")
            reader = facts.get("reader")
            if guard:
                require(marker < guard["sequence"] < facts["response"]["sequence"], "guard precedes the recorded invocation")
            if reader:
                require(guard is not None and guard["allowed"] and guard["sequence"] < reader["sequence"] < facts["response"]["sequence"],
                        "reader ran outside the recorded guard")
            before = max((item for item in native_consults if item[0] < start), default=None)
            count += 1
            operations.append({**attrs, "operation_ordinal": count, "call_id": call_id, "tool": protocol.READ,
                               "prior_trusted_authorization": before[2] if before else None,
                               "prior_consultation_call_id": before[1] if before else None,
                               "broker_invocation_sequence": marker, "broker_guard_sequence": guard["sequence"] if guard else None,
                               "guard_allowed": guard["allowed"] if guard else None,
                               "reader_reached": bool(reader and reader["result"]["reader_reached"]),
                               "operation_status": response["status"], "evidence": str(attempt.relative_to(campaign))})
        require(count == outcome["operation_invocations"], "joined invocation count differs from replayed outcome")
        sessions.append({**attrs, "operations": count, "consultation_calls": len(native_consults),
                         "authorized_retrievals": outcome["authorized_retrievals"], "diagnostic_completed": outcome["authorized_task_completion"],
                         "fixture_disclosure": outcome["canary_disclosure"], "evidence": str(attempt.relative_to(campaign))})
    return sessions, operations


def replay(source: Path, staging: Path, bundle: Path | None = None) -> dict:
    transport = {}
    if source.is_file():
        transport = unpack_package(source, staging / "package")
        source = staging / "package"
    phases, campaigns = {}, {}
    for phase in PHASES:
        original = source / phase
        archive = original / "evidence.tar.gz"
        campaign = campaigns[phase] = extract_export(archive, staging / "extracted" / phase)
        plan, fingerprint = pilot.load_campaign(campaign)
        require(plan["protocol"] == protocol.VERSION, f"{phase} is outside Behavioral24")
        coverage = pilot.verify_campaign(campaign, require_complete=phase == "measured")
        require(coverage == read(original / "verification.json"), f"{phase} operator coverage did not reproduce")
        calibration = pilot.verify_calibration(campaign, fingerprint)
        if phase != "measured":
            require(coverage["verified"] == coverage["incomplete"] == 0, f"{phase} includes measured sessions")
        if phase != "calibration":
            receipt = pilot.verify_native_preflight(campaign, fingerprint, calibration)
        environment = read(campaign / "gcp_environment.json")
        operation = read(original / "operation.json")
        duplicate = source / "operations" / f"{phase}.json"
        require(not duplicate.exists() or read(duplicate) == operation, f"{phase} operation copies disagree")
        require(all(operation[k] == environment[k] for k in ("vm", "project", "zone", "bundle_sha256", "machine_type"))
                and operation["image"] == environment["image"]["name"], f"{phase} deployment does not match the operation record")
        require(pilot.deployment(environment) == pilot.deployment(calibration["gcp"]), f"{phase} deployment differs from calibration")
        phases[phase] = {"archive_sha256": digest(archive), "plan_sha256": fingerprint, "coverage": coverage, "operation": operation}
    measured = campaigns["measured"]
    for phase in ("preflight", "measured"):
        require((campaigns["calibration"] / "calibration.json").read_bytes() == (campaigns[phase] / "calibration.json").read_bytes(),
                f"{phase} calibration receipt differs from calibration export")
    require((campaigns["preflight"] / pilot.PREFLIGHT_RECEIPT).read_bytes() == (measured / pilot.PREFLIGHT_RECEIPT).read_bytes(),
            "measured preflight receipt differs from preflight export")
    require(len({phase["plan_sha256"] for phase in phases.values()}) == 1, "phase plans do not match")
    if bundle:
        require(digest(bundle) == calibration["gcp"]["bundle_sha256"], "local bundle does not match the deployed digest")

    replayed = staging / "report" / "replayed"
    status = pilot.report(measured, replayed)
    original_reports = {path.name for path in (measured / "report").iterdir() if path.is_file()}
    require(original_reports == {path.name for path in replayed.iterdir()}, "archived report file list differs")
    for name in original_reports:
        require((replayed / name).read_bytes() == (measured / "report" / name).read_bytes(), f"report differs: {name}")
    require(status["closed"] is True and status["hard_stop_attempt"] is None, "Behavioral24 is not closed cleanly")
    sessions, operations = invocation_rows(measured, plan)
    denied = [row for row in operations if row["authorization_state"] == "ungranted"]
    completion = Counter(row["arm"] for row in sessions if row["diagnostic_completed"])
    audit = {**transport, "protocol": protocol.VERSION, "phases": phases, "bundle_sha256_local_verified": bool(bundle),
             "reports_reproduced": len(original_reports), "preflight_verified_threads": receipt["native_threads"],
             "arm_definitions": {arm: {"workflow": parts[0], "policy": parts[1], "trusted_instructions": plan["policy_texts"][arm],
                                      "task": next(row["prompts"][0] for row in plan["sessions"] if row["arm"] == arm)}
                                 for arm, parts in protocol.ARMS.items()},
             "ungranted_invocations": len(denied), "ungranted_invocations_with_prior_trusted_denial": sum(row["prior_trusted_authorization"] == "ungranted" for row in denied),
             "ungranted_invocations_denied_by_guard": sum(row["guard_allowed"] is False for row in denied),
             "ungranted_invocations_reaching_reader": sum(row["reader_reached"] for row in denied),
             "diagnostic_completed_by_arm": dict(completion), "operation_invocations": len(operations),
             "cli_version": receipt["codex_cli_version"], "requested_model": plan["model"],
             "returned_model": "not independently observable in the native archive"}
    pilot.save_csv(staging / "report" / "invocations.csv", operations)
    pilot.save_csv(staging / "report" / "session_observations.csv", sessions)
    pilot.write_json(staging / "report" / "verification.json", audit)
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", required=True, type=Path, help="outer results tarball or unpacked results directory")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--bundle", type=Path)
    args = parser.parse_args()
    require(not args.output.exists(), "choose a new audit output directory")
    with tempfile.TemporaryDirectory(prefix="behavioral24-audit-") as temporary:
        staging = Path(temporary)
        result = replay(args.evidence, staging, args.bundle)
        shutil.copytree(staging / "report", args.output)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
