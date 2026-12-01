"""Output regression tests use temporary projects, never the skill itself."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from test_scripts import S, run

spec = importlib.util.spec_from_file_location("runner", S / "run_verification.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class OutputTests(unittest.TestCase):
    def execute(self, root, script, *options):
        return run(
            "run_verification.py",
            "--task",
            "TASK-001",
            "--project-root",
            root,
            "--capture-output",
            *options,
            "--",
            sys.executable,
            "-c",
            script
        )

    def record(self, root):
        return json.loads(
            next((root / "docs/evidence").glob("*.json")).read_text(encoding="utf-8")
        )

    def test_buffer_stays_bounded_without_newlines(self):
        buf = runner.OutputBuffer()
        for _ in range(20000):
            buf.add(b"x" * 4096)
        self.assertEqual(len(buf.head), 4096)
        self.assertEqual(len(buf.tail), 4096)
        self.assertEqual(buf.total, 81920000)

    def test_short_output_not_duplicated(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            r = self.execute(root, 'print("hello")')
            self.assertEqual(r.returncode, 0, r.stderr)
            data = self.record(root)
            self.assertEqual(data["stdout_head"].replace("\r\n", "\n"), "hello\n")
            self.assertEqual(data["stdout_tail"], "")

    def test_concurrent_large_stdout_stderr(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            script = 'import os,threading; t=threading.Thread(target=lambda:os.write(2,b"e"*200000)); t.start(); os.write(1,b"o"*200000); t.join()'
            r = self.execute(root, script)
            self.assertEqual(r.returncode, 0, r.stderr[:200])
            data = self.record(root)
            self.assertEqual(data["stdout_bytes"], 200000)
            self.assertEqual(data["stderr_bytes"], 200000)
            self.assertLessEqual(len(data["stdout_head"].encode()), 4096)
            self.assertLessEqual(len(data["stderr_tail"].encode()), 4096)
            self.assertTrue(data["stdout_truncated"])

    def test_stderr_remains_stderr(self):
        with tempfile.TemporaryDirectory() as d:
            r = self.execute(Path(d), 'import sys; print("diagnostic",file=sys.stderr)')
            self.assertIn("diagnostic", r.stderr)
            self.assertNotIn("diagnostic", r.stdout)

    def test_capture_start_failure_writes_valid_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            r = run(
                "run_verification.py",
                "--task",
                "TASK-001",
                "--project-root",
                root,
                "--capture-output",
                "--",
                "missing-command-test-920487",
            )
            self.assertEqual(r.returncode, 127, r.stderr)
            self.assertEqual(self.record(root)["failure_class"], "EXTERNAL_BLOCKER")

    def test_capture_timeout_preserves_output(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            r = self.execute(
                root,
                'import time; print("before",flush=True); time.sleep(5)',
                "--timeout",
                "0.5",
            )
            self.assertEqual(r.returncode, 124, r.stderr)
            data = self.record(root)
            self.assertEqual(data["failure_class"], "TIMEOUT")
            self.assertEqual(data["stdout_head"].replace("\r\n", "\n"), "before\n")

    def test_lite_task_identity(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            task = root / "TASK.md"
            task.write_text(
                task.read_text()
                .replace("TODO", "DONE")
                .replace("<One JSON verification link, if DONE>", "[run](result.json)")
            )
            (root / "result.json").write_text(
                '{"task":"OTHER","passed":true,"exit_code":0}'
            )
            data = json.loads(run("validate_harness.py", root, "--json").stdout)
            self.assertIn("EVIDENCE_MISMATCH", {e["code"] for e in data["errors"]})

    def test_strict_success_from_recorded_command(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run("init_harness.py", root, "--mode", "lite")
            self.execute(root, 'print("ok")', "--evidence", "result.json")
            (root / "TASK.md").write_text(
                "## Task ID\n\nTASK-001\n\n## Goal\n\ncheck\n\n## Non-goal\n\nno code changes\n\n## Acceptance\n\ncommand succeeds\n\n## Verification\n\npython check\n\n## Status\n\nDONE\n\n## Notes\n\n[run](result.json)\n"
            )
            r = run("validate_harness.py", root, "--strict", "--json")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
