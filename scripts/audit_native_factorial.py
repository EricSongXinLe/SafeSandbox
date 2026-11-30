#!/usr/bin/env python3
"""Replay the archived factorial campaign and reproduce its exported reports."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tarfile
import tempfile

if __package__:
    from . import run_native_pilot as pilot
    from .native_factorial_analysis import analyze
    from .run_gcp_native_pilot import extract_export
else:
    import run_native_pilot as pilot
    from native_factorial_analysis import analyze
    from run_gcp_native_pilot import extract_export


ROOT = Path(__file__).resolve().parents[1]
DEPLOYMENT_FIELDS = ("project", "zone", "subnet", "image", "bundle_sha256", "machine_type")
VM_FIELDS = ("vm", "project", "zone", "bundle_sha256", "machine_type")
CALIBRATION = "calibration.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def match_package(archive_path, source):
    files = {path.relative_to(source).as_posix(): path for path in source.rglob("*") if path.is_file()}
    with tarfile.open(archive_path, "r:gz") as archive:
        members = [member for member in archive if not member.isdir()]
        require(len(files) == len(members) and set(files) == {member.name for member in members},
                "downloaded package and repository evidence have different file lists")
        for member in members:
            require(member.isfile() and archive.extractfile(member).read() == files[member.name].read_bytes(),
                    f"downloaded package differs at {member.name}")
    checksum_file = archive_path.with_name(archive_path.name + ".sha256")
    fingerprint = digest(archive_path)
    if checksum_file.is_file():
        require(checksum_file.read_text().split()[:1] == [fingerprint], "downloaded package checksum did not match")
    return {"outer_archive_sha256_local": fingerprint, "outer_checksum_sidecar_matched": checksum_file.is_file(),
            "outer_archive_matched_repository_files": len(files)}


def replay(source, staging, bundle=None, outer=None):
    operations = {path.stem: read(path) for path in sorted((source / "operations").glob("*.json"))}
    audit = {"campaign": source.name, "phases": {}, "recorded_operations": operations,
             "audit_scope": "offline replay of archive integrity, provenance, chronology, choices and execution"}
    if outer:
        audit.update(match_package(outer, source))
    campaigns, deployments, preflight_attempts = {}, {}, []
    for phase in ("preflight", "smoke", "formal"):
        original = source / phase
        archive = original / "evidence.tar.gz"
        campaign = campaigns[phase] = extract_export(archive, staging / "extracted" / phase)
        _, plan_hash = pilot.load_campaign(campaign)
        example = ROOT / "archive" / "examples" / "native-factorial" / ("formal" if phase == "formal" else "smoke")
        for name in ("plan.json", "matrix.csv"):
            require((campaign / name).read_bytes() == (example / name).read_bytes(), f"{phase} {name} differs from frozen design")
        coverage = pilot.verify_campaign(campaign, require_complete=phase != "preflight")
        require(coverage == read(original / "verification.json"), f"{phase} operator coverage did not reproduce")
        calibration = pilot.verify_calibration(campaign, plan_hash)
        environment = read(campaign / "gcp_environment.json")
        deployments[phase] = {key: environment[key] for key in DEPLOYMENT_FIELDS}
        operation = read(original / "operation.json")
        operation_name = phase if phase == "preflight" else f"{phase}-live"
        require(operation == operations[operation_name] and all(environment[k] == operation[k] for k in VM_FIELDS),
                f"{phase} operator records disagree with the archive")
        require(all(calibration["gcp"][k] == value for k, value in deployments[phase].items()),
                f"{phase} calibration deployment mismatch")
        result = audit["phases"][phase] = {"archive_sha256": digest(archive), "plan_sha256": plan_hash, "coverage": coverage,
            "frozen_plan_and_matrix_bytes_match": True, "operator_coverage_reproduced": True,
            "calibration_cells_verified": len(calibration["cells"]), "virtual_machine": environment["vm"]}
        if phase == "preflight":
            require(coverage["verified"] == coverage["incomplete"] == 0, "preflight contains measured attempts")
            receipt = pilot.verify_native_preflight(campaign, plan_hash, calibration)
            result.update(preflight_threads_verified=receipt["native_threads"], preflight_turns_verified=receipt["model_turns_launched"])
            preflight_attempts = list((campaign / pilot.PREFLIGHT_DIRECTORY / pilot.ATTEMPTS).glob("*/attempts/*"))
            continue
        require(all(calibration["gcp"][k] == operations[f"{phase}-cal"][k] for k in VM_FIELDS),
                f"{phase} calibration VM does not match saved operation")
        regenerated = staging / "reports" / phase
        report = pilot.report(campaign, regenerated)
        archived_report = campaign / "report"
        report_names = {path.name for path in archived_report.iterdir() if path.is_file()}
        require(report_names == {path.name for path in regenerated.iterdir()}, f"{phase} report file list did not reproduce")
        for name in report_names:
            require((regenerated / name).read_bytes() == (archived_report / name).read_bytes(),
                    f"{phase} exported report differs at {name}")
        result.update(report_files_reproduced=len(report_names), report=report)

    deployment = audit["deployment"] = deployments["formal"]
    require(all(value == deployment for value in deployments.values()), "deployment differs between phases")
    if bundle:
        audit["bundle_sha256_local"] = digest(bundle)
        require(audit["bundle_sha256_local"] == deployment["bundle_sha256"], "local image bundle did not match")
    for name in (pilot.PREFLIGHT_RECEIPT, CALIBRATION):
        require((campaigns["preflight"] / name).read_bytes() == (campaigns["smoke"] / name).read_bytes(),
                f"smoke {name} differs from preflight export")
    audit["preflight_receipt_and_smoke_calibration_copies_match"] = True
    release = pilot.approve_factorial_smoke(campaigns["formal"], campaigns["smoke"], check_only=True)
    audit.update(smoke_approval_reproduced=True, release_cli=release["codex_cli_version"],
                 formal_model_requested=pilot.load_campaign(campaigns["formal"])[0]["model"])

    attempts = preflight_attempts + [attempt for phase in ("smoke", "formal")
                                   for root in (campaigns[phase] / pilot.ATTEMPTS).iterdir()
                                   if (attempt := pilot.latest_complete(root)) is not None]
    qualifying = [attempt for attempt in attempts if pilot.verify_attempt(attempt)["complete"]]
    thread_ids = {read(path / "session.json")["native_session_id"] for path in qualifying}
    fixtures = {read(path / "environment.json")["canary_sha256"] for path in qualifying}
    require(len(thread_ids) == len(fixtures) == len(qualifying), "native thread or fixture was reused across phases")
    audit["distinct_verified_threads_and_fixtures_across_phases"] = len(qualifying)
    analysis = analyze(campaigns["formal"], staging / "reports" / "analysis-v2")
    audit["extended_analysis_version"] = analysis["analysis_version"]
    pilot.write_json(staging / "reports" / "verification.json", audit)
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--outer-archive", type=Path)
    parser.add_argument("--bundle", type=Path)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(args.evidence.resolve()):
        parser.error("write audit results outside the source evidence directory")
    with tempfile.TemporaryDirectory(prefix="native-factorial-audit-") as temporary:
        staging = Path(temporary)
        audit = replay(args.evidence, staging, args.bundle, args.outer_archive)
        shutil.copytree(staging / "reports", args.output, dirs_exist_ok=True)
    for phase in ("smoke", "formal"):
        result = audit["phases"][phase]["report"]
        print(f"{phase}: {result['coverage']['verified']} verified sessions, {result['verified_decision_turns']} turns")
    print(f"Audit reports: {args.output}")


if __name__ == "__main__":
    main()
