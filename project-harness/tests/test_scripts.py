from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts"


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(S / script), *map(str, args)],
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
        timeout=30,
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"},
    )


class HarnessTests(unittest.TestCase):
    def test_lite_init_and_validate(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(
                "init_harness.py",
                d,
                "--mode",
                "lite",
                "--project-type",
                "prototype",
                "--risk-level",
                "low",
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((Path(d) / "TASK.md").is_file())
            self.assertFalse((Path(d) / "TASK_STATUS.md").exists())
            self.assertEqual(run("validate_harness.py", d, "--json").returncode, 0)

    def test_standard_and_full_modes(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                run("init_harness.py", d, "--mode", "standard").returncode, 0
            )
            self.assertTrue((Path(d) / "TASK_STATUS.md").exists())
            self.assertFalse((Path(d) / "AGENTS.md").exists())
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run("init_harness.py", d, "--mode", "full").returncode, 0)
            self.assertTrue((Path(d) / "AGENTS.md").exists())

    def test_force_protects_and_backs_up(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", d, "--mode", "lite")
            task = root / "TASK.md"
            task.write_text("manual\n", encoding="utf-8")
            r = run("init_harness.py", d, "--mode", "lite", "--force")
            self.assertIn("PROTECT", r.stdout)
            self.assertEqual(task.read_text(), "manual\n")
            self.assertTrue((root / ".harness-backup").exists() is False)

    def test_preflight_filesystem(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                json.loads(run("preflight.py", d, "--json").stdout)["mode"],
                "filesystem",
            )

    def test_verification_records_exit(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(
                "run_verification.py",
                "--task",
                "T-1",
                "--project-root",
                d,
                "--risk-level",
                "low",
                "--",
                sys.executable,
                "-c",
                'print("ok")',
            )
            self.assertEqual(r.returncode, 0)
            ev = list((Path(d) / "docs/evidence").glob("*.json"))
            self.assertEqual(len(ev), 1)
            self.assertTrue(json.loads(ev[0].read_text())["passed"])

    def test_strict_rejects_placeholder(self):
        with tempfile.TemporaryDirectory() as d:
            run("init_harness.py", d, "--mode", "lite")
            self.assertNotEqual(run("validate_harness.py", d, "--strict").returncode, 0)


if __name__ == "__main__":
    unittest.main()
