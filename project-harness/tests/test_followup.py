import json
import tempfile
import unittest
from pathlib import Path

from test_scripts import run


class FollowupTests(unittest.TestCase):
    def test_ordinary_files_are_ambiguous(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "TASK_STATUS.md").write_text("ordinary")
            (root / "AGENTS.md").write_text("ordinary")
            result = run("init_harness.py", root, "--mode", "lite")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("AMBIGUOUS_EXISTING_STRUCTURE", result.stderr)

    def test_manifest_mode_is_authoritative(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".harness-manifest.json").write_text(
                json.dumps({"schema_version": 1, "mode": "lite", "files": {}})
            )
            result = run("init_harness.py", root, "--mode", "standard")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("MODE_MIGRATION_REQUIRED", result.stderr)

    def test_manifest_strict_hash(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            (root / "TASK.md").write_text((root / "TASK.md").read_text() + "edit")
            result = run("validate_harness.py", root, "--strict", "--json")
            self.assertIn(
                "MANIFEST_HASH_MISMATCH",
                {x["code"] for x in json.loads(result.stdout)["warnings"]},
            )

    def test_blocked_needs_action_strict(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "standard")
            (root / "TASK_STATUS.md").write_text(
                "| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T | BLOCKED | g | a | blocker pending |\n"
            )
            result = run("validate_harness.py", root, "--strict", "--json")
            self.assertIn("BLOCKED_WITHOUT_ACTION", result.stdout)

    def test_manifest_mode_and_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            path = root / ".harness-manifest.json"
            data = json.loads(path.read_text())
            data["mode"] = "full"
            data["files"]["missing.md"] = {"sha256": "0" * 64}
            path.write_text(json.dumps(data))
            result = json.loads(
                run("validate_harness.py", root, "--strict", "--json").stdout
            )
            codes = {x["code"] for x in result["errors"]}
            self.assertIn("MANIFEST_MODE_MISMATCH", codes)
            self.assertIn("MANIFEST_FILE_MISSING", codes)

    def test_manifest_invalid_schema_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            (root / ".harness-manifest.json").write_text('{"mode":"lite","files":[]}')
            self.assertIn(
                "MANIFEST_INVALID",
                run("validate_harness.py", root, "--strict", "--json").stdout,
            )

    def test_ordinary_task_index_alone_is_ambiguous(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "TASK_STATUS.md").write_text("ordinary")
            result = run("init_harness.py", root, "--mode", "lite")
            self.assertIn("AMBIGUOUS_EXISTING_STRUCTURE", result.stderr)
            self.assertFalse((root / "TASK.md").exists())

    def test_valid_blocker_has_reason_and_action(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "standard")
            (root / "TASK_STATUS.md").write_text(
                "| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T | BLOCKED | g | a | reason: API unavailable; next action: owner restores API |\n"
            )
            result = json.loads(
                run("validate_harness.py", root, "--strict", "--json").stdout
            )
            self.assertNotIn(
                "BLOCKED_WITHOUT_ACTION", {x["code"] for x in result["errors"]}
            )

    def test_vague_blocked_action_is_unclear(self):
        for action in ("pending", "待定", "wait"):
            with self.subTest(action=action), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                run("init_harness.py", root, "--mode", "standard")
                (root / "TASK_STATUS.md").write_text(
                    f"| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T | BLOCKED | g | a | reason: dependency unavailable; next action: {action} |\n",
                    encoding="utf-8",
                )
                result = run("validate_harness.py", root, "--strict", "--json")
                self.assertIn("BLOCKED_ACTION_UNCLEAR", result.stdout)

    def test_specific_blocked_action_is_clear(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "standard")
            (root / "TASK_STATUS.md").write_text(
                "| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T | BLOCKED | g | a | reason: API unavailable; next action: API owner restores endpoint and reruns contract test |\n"
            )
            result = json.loads(
                run("validate_harness.py", root, "--strict", "--json").stdout
            )
            self.assertNotIn(
                "BLOCKED_ACTION_UNCLEAR", {x["code"] for x in result["errors"]}
            )
