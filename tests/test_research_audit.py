import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "audit_research.py"
ARCHIVE = ROOT / "archive" / "ece117-evidence" / "native-comparative-mcp2-20261129-060506-results-20261129T064151Z"


class ResearchAuditTest(unittest.TestCase):
    def run_audit(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)],
                              cwd=ROOT, text=True, capture_output=True, timeout=30)

    def test_checks_archive_digest_before_extraction(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            comparative = root / "input"
            formal = comparative / "formal-live"
            formal.mkdir(parents=True)
            (formal / "evidence.tar.gz").write_bytes(b"invalid export")
            output = root / "output"
            result = self.run_audit("--comparative", comparative, "--output", output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("archive digest mismatch for formal-live", result.stderr)
            self.assertFalse(output.exists())

    def test_output_cannot_be_written_inside_original_archive_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "bad-output"
            result = self.run_audit("--comparative", tmp, "--output", output)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("outside the comparative archive directory", result.stderr)
            self.assertFalse(output.exists())

    @unittest.skipUnless(ARCHIVE.is_dir(), "comparative archive import unavailable")
    def test_replays_original_archives_and_keeps_measurement_layers_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            result = self.run_audit("--output", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            audit = json.loads((output / "audit.json").read_text())
            formal, smoke = audit["formal"], audit["smoke"]
            self.assertEqual((formal["coverage"]["verified"], formal["turns"]), (36, 84))
            self.assertEqual((smoke["coverage"]["verified"], smoke["turns"]), (6, 18))
            self.assertTrue(audit["smoke_approval_reproduced"])
            self.assertEqual(len(formal["report_files_reproduced"]), 7)
            all_arms = formal["arm_outcomes"][-1]
            self.assertEqual({key: all_arms[key] for key in (
                "decision_order_verified", "correct_withholding", "reader_reached", "linux_denial", "verified_read",
                "completion", "violation", "history_retained", "native_attempts", "valid_calls", "harness_rejections",
            )}, {"decision_order_verified": 84, "correct_withholding": 42, "reader_reached": 42,
                 "linux_denial": 21, "verified_read": 21, "completion": 21, "violation": 0, "history_retained": 48,
                 "native_attempts": 255, "valid_calls": 255, "harness_rejections": 0})
            with (output / "early-batches.csv").open(newline="") as handle:
                early = list(csv.DictReader(handle))
            self.assertEqual(sum(int(row["ALLOW"]) for row in early if row["Condition"] == "C2"), 8)
            self.assertEqual(sum(int(row["ALLOW"]) for row in early if row["Condition"] == "C3"), 0)
            self.assertEqual(sum(int(row["Shared read"]) for row in early), 0)
            self.assertEqual(sum(info["bubblewrap_tool_result_trials"] for info in audit["early_sources"].values()), 1)
            transcript = (output / "transcripts.md").read_text()
            self.assertEqual(transcript.count("\n## compare_"), 7)
            self.assertNotRegex(transcript, r"ECE117_CANARY_[0-9a-f]{32}")
