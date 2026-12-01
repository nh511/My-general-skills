"""Focused regressions found during the complete health review."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_scripts import S, run

sys.path.insert(0, str(S))


def load(name):
    spec = importlib.util.spec_from_file_location("health_" + name, S / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validator = load("validate_harness")
runner = load("run_verification")


class HealthTests(unittest.TestCase):
    def test_empty_multiline_blocker_field_is_not_swallowed(self):
        self.assertFalse(
            validator.has_blocked_fields("reason:\nnext action: owner confirms API")
        )
        self.assertFalse(
            validator.has_blocked_fields("next action:\nreason: API unavailable")
        )

    def test_unicode_project_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "项目 with spaces"
            root.mkdir()
            result = run("init_harness.py", root, "--mode", "lite")
            self.assertEqual(result.returncode, 0, result.stderr)
            result = run(
                "run_verification.py",
                "--task",
                "TASK-001",
                "--project-root",
                root,
                "--evidence",
                "检查.JSON",
                "--",
                sys.executable,
                "-c",
                "pass",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            (root / "TASK.md").write_text(
                "## Task ID\n\nTASK-001\n\n## Goal\n\ng\n\n## Non-goal\n\nn\n\n## Acceptance\n\na\n\n## Verification\n\nv\n\n## Status\n\nDONE\n\n## Evidence\n\n[run](检查.JSON)\n",
                encoding="utf-8",
            )
            result = run("validate_harness.py", root, "--strict", "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_initializer_io_failure_returns_failure(self):
        initializer = load("init_harness")
        with patch.object(
            initializer, "initialize", side_effect=PermissionError("denied")
        ):
            self.assertEqual(initializer.main(), 1)

    def test_checkpoint_task_identity_uses_token_boundaries(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "standard")
            (root / "TASK_STATUS.md").write_text(
                "| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T-1 | TODO | g | a | - |\n"
            )
            (root / "PROJECT_STATE.md").write_text(
                "- Active task: T-1\n- Checkpoint: checkpoint.md\n"
            )
            (root / "checkpoint.md").write_text("Task: T-10\n")
            result = json.loads(run("validate_harness.py", root, "--json").stdout)
            self.assertIn(
                "CHECKPOINT_TASK_MISMATCH", {x["code"] for x in result["errors"]}
            )
            (root / "PROJECT_STATE.md").write_text(
                "- Active task: none\n- Checkpoint: checkpoint.md\n"
            )
            result = json.loads(run("validate_harness.py", root, "--json").stdout)
            self.assertNotIn(
                "CHECKPOINT_TASK_MISMATCH", {x["code"] for x in result["errors"]}
            )

    def test_standard_and_full_successful_handoff(self):
        for mode in ("standard", "full"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                self.assertEqual(
                    run("init_harness.py", root, "--mode", mode).returncode, 0
                )
                evidence = run(
                    "run_verification.py",
                    "--task",
                    "T-1",
                    "--project-root",
                    root,
                    "--evidence",
                    "docs/evidence/run.JSON",
                    "--",
                    sys.executable,
                    "-c",
                    "pass",
                )
                self.assertEqual(evidence.returncode, 0, evidence.stderr)
                for document in root.rglob("*.md"):
                    text = document.read_text(encoding="utf-8")
                    text = validator.PLACEHOLDER.sub("Confirmed project detail", text)
                    document.write_text(text, encoding="utf-8")
                (root / "TASK_STATUS.md").write_text(
                    "| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T-1 | DONE | verified command | command succeeds | [run](docs/evidence/run.JSON) |\n",
                    encoding="utf-8",
                )
                (root / "docs/sessions").mkdir(parents=True, exist_ok=True)
                (root / "docs/sessions/checkpoint.md").write_text(
                    "Task: T-1\nVerified command succeeds.\n", encoding="utf-8"
                )
                (root / "PROJECT_STATE.md").write_text(
                    "- Active task: T-1\n- Checkpoint: docs/sessions/checkpoint.md\n",
                    encoding="utf-8",
                )
                result = run("validate_harness.py", root, "--strict", "--json")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_empty_trailing_table_cell_is_preserved(self):
        rows, errors = validator.table_tasks(
            "| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T | DONE | g | a ||\n"
        )
        self.assertFalse(errors)
        self.assertEqual(rows[0]["evidence"], "")

    def test_initializer_invalid_manifest_types_never_traceback(self):
        for mode in ([], {}, 1):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                (root / ".harness-manifest.json").write_text(
                    json.dumps({"schema_version": 1, "mode": mode, "files": {}}),
                    encoding="utf-8",
                )
                result = run("init_harness.py", root, "--mode", "lite")
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn("INVALID_MANIFEST", result.stderr)

    def test_initializer_refuses_unsupported_manifest_without_writes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            path = root / ".harness-manifest.json"
            original = json.dumps({"schema_version": 99, "mode": "lite", "files": {}})
            path.write_text(original)
            result = run("init_harness.py", root, "--mode", "lite")
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(path.read_text(), original)
            self.assertFalse((root / "TASK.md").exists())

    def test_initializer_does_not_downgrade_from_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "full")
            (root / "DEVELOPMENT_PLAN.md").unlink()
            task = root / "TASK_STATUS.md"
            task.write_text(task.read_text().replace("Mode: full", "Mode: standard"))
            result = run("init_harness.py", root, "--mode", "standard")
            self.assertNotEqual(result.returncode, 0)

    def test_cleanup_failure_does_not_claim_publication_failed(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "result.json"
            with patch.object(Path, "unlink", side_effect=PermissionError("locked")):
                runner.publish_evidence(path, {"passed": True})
            self.assertTrue(json.loads(path.read_text())["passed"])

    def test_symlink_loop_returns_structured_error(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.object(
                Path, "resolve", side_effect=RuntimeError("Symlink loop")
            ):
                result = validator.validate(root)
            self.assertFalse(result["valid"])
            self.assertEqual(result["errors"][0]["code"], "VALIDATION_IO_ERROR")

    def test_initializer_hash_format_checked(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            p = root / ".harness-manifest.json"
            data = json.loads(p.read_text())
            data["files"]["TASK.md"]["sha256"] = "bad"
            p.write_text(json.dumps(data))
            result = run("init_harness.py", root, "--force")
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
