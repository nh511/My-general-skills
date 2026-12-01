#!/usr/bin/env python3
"""Scaffold a repository memory layer without overwriting existing files."""
from __future__ import annotations

import argparse
from pathlib import Path


def write_if_missing(path: Path, content: str, force: bool) -> str:
    if path.exists() and not force:
        return f"SKIP existing: {path}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return f"WRITE: {path}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--project-name", default=None)
    parser.add_argument("--force", action="store_true", help="overwrite only the generic files; review before use")
    args = parser.parse_args()
    root = args.project_root.resolve()
    name = args.project_name or root.name

    files = {
        "AGENTS.md": f"""# {name} agent rules\n\n## Scope\n\nDescribe stable project rules, architecture boundaries, verification entry points, and generated-file policy here.\n\n## Working method\n\nRead PROJECT_STATE.md, the active checkpoint, the selected task contract, and only direct dependencies. Do not claim DONE without current evidence.\n""",
        "PROJECT_BRIEF.md": f"""# {name} project brief\n\n## Purpose\n\n<Confirmed problem and primary user flow>\n\n## MVP\n\n<Confirmed minimum outcome>\n\n## Non-goals\n\n<Explicitly out of scope>\n\n## Constraints and success measures\n\n<Platforms, dependencies, quality, performance, security, compatibility, and acceptance>\n""",
        "DEVELOPMENT_PLAN.md": f"""# {name} development plan\n\n## Phases\n\n<Phase, dependency, and integration-gate plan>\n\n## Task contract template\n\nEach task records goal, non-goal, dependencies, outputs, acceptance, verification, environment needs, and direct consumers.\n""",
        "TASK_STATUS.md": """# Task status\n\nAuthority: DEVELOPMENT_PLAN.md and the task acceptance sections.\n\n| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n| <ID> | TODO | <goal> | <acceptance> | <link or note> |\n""",
        "PROJECT_STATE.md": """# Project state\n\nUpdated: <date>. This is a navigation snapshot, not live environment proof.\n\n## Status\n\n- DONE: 0\n- REVIEW: 0\n- IN_PROGRESS: 0\n- BLOCKED: 0\n- TODO: <count>\n\n## Active slice\n\n- Task: none\n- Checkpoint: none\n- Current phase: <phase>\n- Next authorized action: <action>\n- External blockers: none known\n\nRead live Git before trusting commit or workspace claims.\n""",
        "DECISIONS.md": """# Decisions\n\nRecord durable decisions with date, context, decision, alternatives, consequences, and affected contracts.\n""",
        "ENVIRONMENT_HANDOFF.md": """# Environment handoff\n\nRecord reproducible toolchain, dependency, setup, build, test, and clean-machine recovery steps. Do not store credentials, private tokens, or generated caches.\n""",
        "docs/sessions/README.md": """# Session checkpoints\n\nUse `<date>-<task-id>-checkpoint.md`. Keep each checkpoint concise and record verified results, remaining acceptance, failure attempts, user changes, and the next exact action.\n""",
        "docs/evidence/README.md": """# Evidence\n\nStore concise, versioned verification summaries here. Keep raw logs and generated output according to the project policy; never commit secrets.\n""",
        "docs/contracts/README.md": """# Contracts\n\nStore public interfaces, schemas, ownership, invariants, error behavior, lifecycle, and compatibility rules here. Contracts must be backed by code or tests where practical.\n""",
    }
    print(f"Project root: {root}")
    for relative, content in files.items():
        print(write_if_missing(root / relative, content, args.force))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
