import json
import tempfile
import unittest
from pathlib import Path

from test_scripts import run


class ManifestTests(unittest.TestCase):
    def test_manifest_version_is_checked(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            path = root / ".harness-manifest.json"
            data = json.loads(path.read_text())
            data["schema_version"] = 2
            path.write_text(json.dumps(data))
            result = run("validate_harness.py", root, "--strict", "--json")
            self.assertIn("MANIFEST_VERSION_UNSUPPORTED", result.stdout)

    def test_manifest_hash_format_is_checked(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            path = root / ".harness-manifest.json"
            data = json.loads(path.read_text())
            data["files"]["TASK.md"]["sha256"] = "bad"
            path.write_text(json.dumps(data))
            result = run("validate_harness.py", root, "--strict", "--json")
            self.assertIn("MANIFEST_INVALID", result.stdout)

    def test_manifest_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            path = root / ".harness-manifest.json"
            data = json.loads(path.read_text())
            data["files"]["../outside.md"] = {"sha256": "0" * 64}
            path.write_text(json.dumps(data))
            result = run("validate_harness.py", root, "--strict", "--json")
            self.assertIn("MANIFEST_PATH_INVALID", result.stdout)

    def test_manifest_hash_mismatch_is_warning_not_validity_failure(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            (root / "TASK.md").write_text((root / "TASK.md").read_text() + "edited")
            result = json.loads(
                run("validate_harness.py", root, "--strict", "--json").stdout
            )
            self.assertNotIn(
                "MANIFEST_HASH_MISMATCH", {x["code"] for x in result["errors"]}
            )
            self.assertIn(
                "MANIFEST_HASH_MISMATCH", {x["code"] for x in result["warnings"]}
            )

    def test_manifest_mode_type_is_checked(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            path = root / ".harness-manifest.json"
            data = json.loads(path.read_text())
            data["mode"] = 1
            path.write_text(json.dumps(data))
            result = run("validate_harness.py", root, "--strict", "--json")
            self.assertIn("MANIFEST_INVALID", result.stdout)

    def test_manifest_windows_and_backslash_paths_are_rejected(self):
        for relative in ("C:/outside.txt", "docs\\outside.md"):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                run("init_harness.py", root, "--mode", "lite")
                path = root / ".harness-manifest.json"
                data = json.loads(path.read_text())
                data["files"][relative] = {"sha256": "0" * 64}
                path.write_text(json.dumps(data))
                result = run("validate_harness.py", root, "--strict", "--json")
                self.assertIn("MANIFEST_PATH_INVALID", result.stdout)

    def test_untracked_generated_file_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            extra = root / "AGENTS.md"
            extra.write_text("<!-- project-harness: generated-template -->\n")
            result = json.loads(
                run("validate_harness.py", root, "--strict", "--json").stdout
            )
            self.assertIn(
                "UNTRACKED_GENERATED_FILE", {x["code"] for x in result["warnings"]}
            )
