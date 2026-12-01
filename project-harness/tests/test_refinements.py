"""Targeted regressions for evidence publication and workflow routing."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

from test_scripts import run


class RefinementTests(unittest.TestCase):
    def test_legacy_full_is_identified_without_mode_marker(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "TASK_STATUS.md").write_text("# Legacy tasks\n", encoding="utf-8")
            (root / "DEVELOPMENT_PLAN.md").write_text("# Plan\n", encoding="utf-8")
            result = json.loads(run("validate_harness.py", root, "--json").stdout)
            self.assertEqual(result["mode"], "full")
            missing = {
                e.get("path") for e in result["errors"] if e["code"] == "MISSING_FILE"
            }
            self.assertIn("ENVIRONMENT_HANDOFF.md", missing)

    def test_mixed_records_are_explicitly_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "TASK.md").write_text("# Lite\n")
            (root / "TASK_STATUS.md").write_text("# Standard\n")
            result = json.loads(run("validate_harness.py", root, "--json").stdout)
            self.assertEqual(result["state"], "conflict")
            self.assertIn(
                "MIXED_HARNESS_RECORDS", {e["code"] for e in result["errors"]}
            )

    def test_notes_reference_does_not_replace_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run("init_harness.py", root, "--mode", "lite")
            run(
                "run_verification.py",
                "--task",
                "TASK-001",
                "--project-root",
                root,
                "--evidence",
                "result.json",
                "--",
                sys.executable,
                "-c",
                "pass",
            )
            (root / "reference.md").write_text("# Reference\n")
            (root / "TASK.md").write_text(
                "## Task ID\n\nTASK-001\n\n## Goal\n\ncheck\n\n## Non-goal\n\nno changes\n\n## Acceptance\n\ncheck succeeds\n\n## Verification\n\npython check\n\n## Status\n\nDONE\n\n## Evidence\n\n[run](result.json)\n\n## Notes\n\n[reference](reference.md)\n"
            )
            r = run("validate_harness.py", root, "--strict", "--json")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            # A normal reference/success JSON in Notes must not fill an empty Evidence section.
            p = root / "TASK.md"
            p.write_text(
                p.read_text()
                .replace("[run](result.json)", "")
                .replace("[reference](reference.md)", "[run](result.json)")
            )
            result = json.loads(
                run("validate_harness.py", root, "--strict", "--json").stdout
            )
            self.assertIn(
                "DONE_WITHOUT_EVIDENCE", {e["code"] for e in result["errors"]}
            )

    def test_command_created_evidence_is_not_replaced(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = run(
                "run_verification.py",
                "--task",
                "T",
                "--project-root",
                root,
                "--evidence",
                "result.json",
                "--",
                sys.executable,
                "-c",
                'from pathlib import Path; Path("result.json").write_text("keep me")',
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((root / "result.json").read_text(), "keep me")
            self.assertIn("EVIDENCE_PUBLISH_FAILED", result.stderr)
            staged = list(root.glob(".harness-evidence-*.tmp"))
            self.assertEqual(len(staged), 1)
            self.assertTrue(json.loads(staged[0].read_text())["passed"])

    def test_obvious_token_argument_is_rejected_before_execution(self):
        for prefix in ("sk-", "ghp_", "github_pat_"):
            with self.subTest(
                prefix=prefix
            ), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                result = run(
                    "run_verification.py",
                    "--task",
                    "T",
                    "--project-root",
                    root,
                    "--",
                    sys.executable,
                    "-c",
                    'from pathlib import Path; Path("executed").touch()',
                    prefix + "EXAMPLEFAKETOKEN123456789",
                )
                self.assertEqual(result.returncode, 2)
                self.assertFalse((root / "executed").exists())


if __name__ == "__main__":
    unittest.main()
