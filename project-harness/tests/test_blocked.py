"""Strict blocker rules are explicit formatting checks, not semantic acceptance."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from test_scripts import S, run

sys.path.insert(0, str(S))

spec = importlib.util.spec_from_file_location(
    "blocked_validator", S / "validate_harness.py"
)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class BlockedTests(unittest.TestCase):
    def codes(self, root, strict):
        result = run(
            "validate_harness.py", root, "--json", *(["--strict"] if strict else [])
        )
        self.assertNotIn("Traceback", result.stderr)
        return {x["code"] for x in json.loads(result.stdout)["errors"]}

    def test_all_modes_reject_vague_action_only_in_strict(self):
        for mode in ("lite", "standard", "full"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                run("init_harness.py", root, "--mode", mode)
                if mode == "lite":
                    (root / "TASK.md").write_text(
                        "## Goal\n\ng\n\n## Non-goal\n\nn\n\n## Acceptance\n\na\n\n## Verification\n\nv\n\n## Status\n\nBLOCKED\n\n## Notes\n\nreason: API unavailable; next action: wait\n",
                        encoding="utf-8",
                    )
                else:
                    (root / "TASK_STATUS.md").write_text(
                        "| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| T | BLOCKED | g | a | reason: API unavailable; next action: wait |\n",
                        encoding="utf-8",
                    )
                self.assertIn("BLOCKED_ACTION_UNCLEAR", self.codes(root, True))
                self.assertNotIn("BLOCKED_ACTION_UNCLEAR", self.codes(root, False))

    def test_punctuation_and_case_do_not_hide_placeholder(self):
        for action in ("WAIT.", "`TBD`", "等待。", "pending!", "待定"):
            with self.subTest(action=action):
                self.assertTrue(
                    validator.unclear_blocked_action(
                        "reason: dependency; next action: " + action
                    )
                )

    def test_chinese_and_multiline_fields(self):
        for text in (
            "原因：接口未确认；下一步：产品负责人确认响应格式",
            "- reason: API unavailable\n- next action: API owner restores endpoint",
            "next action: rerun contract test; reason: service restored",
        ):
            with self.subTest(text=text):
                self.assertTrue(validator.has_blocked_fields(text))
                self.assertFalse(validator.unclear_blocked_action(text))

    def test_empty_or_missing_fields(self):
        for text in (
            "reason: ; next action: wait",
            "reason: next action: wait",
            "reason: unavailable; next action: ",
            "next action: owner confirms API",
        ):
            with self.subTest(text=text):
                self.assertFalse(validator.has_blocked_fields(text))

    def test_specific_wait_is_not_blanket_rejected(self):
        self.assertFalse(
            validator.unclear_blocked_action(
                "reason: approval pending; next action: wait for API owner to approve schema"
            )
        )
        self.assertFalse(
            validator.unclear_blocked_action(
                "原因：权限未授予；下一步：等待管理员批准部署权限"
            )
        )


if __name__ == "__main__":
    unittest.main()
