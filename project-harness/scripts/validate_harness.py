#!/usr/bin/env python3
"""Validate the minimum project harness structure and simple status invariants."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

REQUIRED = (
    "AGENTS.md",
    "PROJECT_BRIEF.md",
    "DEVELOPMENT_PLAN.md",
    "TASK_STATUS.md",
    "PROJECT_STATE.md",
    "DECISIONS.md",
    "ENVIRONMENT_HANDOFF.md",
    "docs/sessions/README.md",
    "docs/evidence/README.md",
    "docs/contracts/README.md",
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    args = parser.parse_args()
    root = args.project_root.resolve()
    errors: list[str] = []
    for relative in REQUIRED:
        if not (root / relative).is_file():
            errors.append(f"missing: {relative}")

    task_file = root / "TASK_STATUS.md"
    if task_file.is_file():
        text = task_file.read_text(encoding="utf-8")
        if "| ID | Status |" not in text:
            errors.append("TASK_STATUS.md has no recognizable task table header")
        for line_no, line in enumerate(text.splitlines(), 1):
            if line.startswith("|") and re.match(r"^\|[^|]+\|[^|]+\|", line):
                parts = [part.strip() for part in line.split("|")]
                if len(parts) >= 4 and parts[1] not in {"ID", "---"}:
                    status = parts[2]
                    if status not in {"TODO", "IN_PROGRESS", "REVIEW", "DONE", "BLOCKED"}:
                        errors.append(f"TASK_STATUS.md:{line_no}: unknown status {status!r}")

    state_file = root / "PROJECT_STATE.md"
    if state_file.is_file() and "Read live Git" not in state_file.read_text(encoding="utf-8"):
        errors.append("PROJECT_STATE.md should warn that cached status is not live proof")

    if errors:
        print("Harness validation failed:")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("Harness validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
