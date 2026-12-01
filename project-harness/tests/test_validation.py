"""Regression tests: structural failures and safe filesystem behavior."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

from test_scripts import run


class ValidationTests(unittest.TestCase):
    def prepare(self, root, status="TODO", evidence="-"):
        result = run("init_harness.py", root, "--mode", "standard")
        self.assertEqual(result.returncode, 0, result.stderr)
        (root / "TASK_STATUS.md").write_text(
            "| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T-1 | "
            + status
            + " | goal | acceptance | "
            + evidence
            + " |\n",
            encoding="utf-8",
        )

    def codes(self, root, *extra):
        result = run("validate_harness.py", root, "--json", *extra)
        self.assertNotIn("Traceback", result.stderr)
        return {x["code"] for x in json.loads(result.stdout)["errors"]}

    def test_uninitialized(self):
        with tempfile.TemporaryDirectory() as d:
            data = json.loads(run("validate_harness.py", d, "--json").stdout)
            self.assertEqual(data["state"], "uninitialized")
            self.assertFalse(
                json.loads(run("validate_harness.py", d, "--strict", "--json").stdout)[
                    "valid"
                ]
            )

    def test_done_without_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root, "DONE")
            self.assertIn("DONE_WITHOUT_EVIDENCE", self.codes(root, "--strict"))

    def test_evidence_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root, "DONE", "[x](x.json)")
            (root / "x.json").write_text('{"task":"OTHER","passed":true,"exit_code":0}')
            self.assertIn("EVIDENCE_MISMATCH", self.codes(root))

    def test_broken_link(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root, "TODO", "[x](missing.md)")
            self.assertIn("BROKEN_LINK", self.codes(root))

    def test_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root, "BLOCKED")
            self.assertIn("BLOCKED_WITHOUT_REASON", self.codes(root, "--strict"))

    def test_duplicate_id(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root)
            p = root / "TASK_STATUS.md"
            p.write_text(p.read_text() + "| T-1 | TODO | goal | test | - |\n")
            self.assertIn("DUPLICATE_TASK_ID", self.codes(root))

    def test_invalid_status(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root, "WRONG")
            self.assertIn("INVALID_STATUS", self.codes(root))

    def test_active_task(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root)
            (root / "PROJECT_STATE.md").write_text("- Active task: UNKNOWN\n")
            self.assertIn("UNKNOWN_ACTIVE_TASK", self.codes(root))

    def test_backup_is_automatic(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            old = (root / "TASK.md").read_bytes()
            run("init_harness.py", root, "--mode", "lite", "--force")
            backups = list((root / ".harness-backup").rglob("TASK.md"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_bytes(), old)

    def test_command_failure_and_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                run(
                    "run_verification.py",
                    "--task",
                    "T",
                    "--project-root",
                    d,
                    "--",
                    sys.executable,
                    "-c",
                    "raise SystemExit(3)",
                ).returncode,
                3,
            )
            self.assertEqual(
                run(
                    "run_verification.py",
                    "--task",
                    "T2",
                    "--project-root",
                    d,
                    "--timeout",
                    "0.05",
                    "--",
                    sys.executable,
                    "-c",
                    "import time; time.sleep(2)",
                ).returncode,
                124,
            )

    def test_bad_encoding(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root)
            (root / "TASK_STATUS.md").write_bytes(b"\xff\xfe\x80")
            self.assertIn("UNREADABLE_DOCUMENT", self.codes(root))

    def test_missing_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root)
            (root / "PROJECT_STATE.md").write_text(
                "- Active task: T-1\n- Checkpoint: missing.md\n"
            )
            self.assertIn("MISSING_CHECKPOINT", self.codes(root))

    def test_possible_secret(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root)
            (root / "DECISIONS.md").write_text("api_key: examplefakecredential12345\n")
            self.assertIn("POSSIBLE_SECRET", self.codes(root))

    def test_link_escape(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root, "TODO", "[outside](../outside.md)")
            self.assertIn("PATH_ESCAPE", self.codes(root))

    def test_dry_run_and_high_risk(self):
        with tempfile.TemporaryDirectory() as d:
            result = run("init_harness.py", d, "--risk-level", "high", "--dry-run")
            self.assertEqual(result.returncode, 0)
            self.assertIn("full", result.stdout)
            self.assertFalse(list(Path(d).iterdir()))

    def test_preflight_explainable_classification(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "notebooks").mkdir()
            data = json.loads(run("preflight.py", root, "--json").stdout)
            self.assertEqual(data["likely_project_type"], "data")
            self.assertIn("classification_reasons", data)

    def test_capture_output_redacts_and_classifies(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            result = run(
                "run_verification.py",
                "--task",
                "T",
                "--project-root",
                root,
                "--failure-class",
                "VERIFICATION_FAILURE",
                "--capture-output",
                "--",
                sys.executable,
                "-c",
                'print("token=secret-value-123456"); raise SystemExit(3)',
            )
            self.assertEqual(result.returncode, 3, result.stderr)
            data = json.loads(next((root / "docs/evidence").glob("*.json")).read_text())
            self.assertEqual(data["failure_class"], "VERIFICATION_FAILURE")
            self.assertNotIn("secret-value-123456", json.dumps(data))

    def test_non_json_done_evidence_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root, "DONE", "[x](x.md)")
            (root / "x.md").write_text("passed")
            self.assertIn("DONE_WITHOUT_EVIDENCE", self.codes(root, "--strict"))

    def test_non_object_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root, "DONE", "[x](x.json)")
            (root / "x.json").write_text("[]")
            self.assertIn("INVALID_EVIDENCE_SCHEMA", self.codes(root))

    def test_mode_migration_is_rejected(self):
        for source, target in [
            ("standard", "full"),
            ("full", "standard"),
            ("lite", "standard"),
        ]:
            for force in [False, True]:
                with self.subTest(
                    source=source, target=target, force=force
                ), tempfile.TemporaryDirectory() as d:
                    root = Path(d)
                    self.assertEqual(
                        run("init_harness.py", root, "--mode", source).returncode, 0
                    )
                    before = {
                        str(p.relative_to(root)): p.read_bytes()
                        for p in root.rglob("*")
                        if p.is_file()
                    }
                    result = run(
                        "init_harness.py",
                        root,
                        "--mode",
                        target,
                        *(["--force"] if force else [])
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("MODE_MIGRATION_REQUIRED", result.stderr)
                    self.assertEqual(
                        before,
                        {
                            str(p.relative_to(root)): p.read_bytes()
                            for p in root.rglob("*")
                            if p.is_file()
                        },
                    )

    def test_evidence_rejects_bad_field_types(self):
        for code, passed in [(False, True), (0.0, True), (0, 1), (None, True)]:
            with self.subTest(
                code=code, passed=passed
            ), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                self.prepare(root, "DONE", "[x](x.json)")
                (root / "x.json").write_text(
                    json.dumps({"task": "T-1", "passed": passed, "exit_code": code})
                )
                self.assertIn("INVALID_EVIDENCE_SCHEMA", self.codes(root))

    def test_checkpoint_bad_encoding(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root)
            (root / "PROJECT_STATE.md").write_text(
                "- Active task: T-1\n- Checkpoint: checkpoint.md\n"
            )
            (root / "checkpoint.md").write_bytes(b"\xff\xfe")
            self.assertIn("UNREADABLE_CHECKPOINT", self.codes(root))

    def test_checkpoint_unreadable_without_active_task(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.prepare(root)
            (root / "PROJECT_STATE.md").write_text(
                "- Active task: none\n- Checkpoint: checkpoint.md\n"
            )
            (root / "checkpoint.md").write_bytes(b"\xff\xfe")
            self.assertIn("UNREADABLE_CHECKPOINT", self.codes(root))

    def test_invalid_manifest_is_not_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            (root / ".harness-manifest.json").write_text('{"files": []}')
            result = run("init_harness.py", root, "--mode", "lite", "--force")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("INVALID_MANIFEST", result.stderr)

    def test_modified_generated_file_is_protected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            p = root / "TASK.md"
            p.write_text(p.read_text() + "manual edit\n")
            # A no-force rerun must not discard the baseline hash.
            run("init_harness.py", root, "--mode", "lite")
            result = run("init_harness.py", root, "--mode", "lite", "--force")
            self.assertIn("PROTECT modified-or-untracked-generated", result.stdout)
            self.assertIn("manual edit", p.read_text())


if __name__ == "__main__":
    unittest.main()
