#!/usr/bin/env python3
"""Create a proportionate harness safely; mode changes require explicit migration."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from harness_manifest import MANIFEST, read_manifest

MARKER = "<!-- project-harness: generated-template -->"


def existing_mode(root):
    if (root / "TASK.md").is_file() and (root / "TASK_STATUS.md").is_file():
        raise ValueError(
            "MIXED_HARNESS_RECORDS: resolve competing task records before writing"
        )
    manifest = read_manifest(root)
    if manifest["mode"] is not None:
        declared_mode = manifest["mode"]
        if declared_mode == "lite" and (root / "TASK_STATUS.md").is_file():
            raise ValueError(
                "MODE_MIGRATION_REQUIRED: manifest conflicts with task index"
            )
        if declared_mode != "lite" and (root / "TASK.md").is_file():
            raise ValueError(
                "MODE_MIGRATION_REQUIRED: manifest conflicts with Lite task"
            )
        return declared_mode
    marker_modes = []
    for path in (root / "TASK.md", root / "TASK_STATUS.md"):
        if path.is_file():
            try:
                text = path.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            for mode in ("lite", "standard", "full"):
                if re.search(rf"^Mode: {mode}\s*$", text, re.MULTILINE):
                    marker_modes.append(mode)
    if len(set(marker_modes)) == 1:
        return marker_modes[0]
    if len(set(marker_modes)) > 1 or (
        (root / "TASK.md").is_file() and (root / "TASK_STATUS.md").is_file()
    ):
        return "ambiguous"
    # Ordinary project files are not proof of a Harness. A confirmed Full structure without markers is ambiguous.
    structural = (root / "TASK_STATUS.md").is_file() and (
        any(
            (root / n).exists()
            for n in ("AGENTS.md", "DEVELOPMENT_PLAN.md", "ENVIRONMENT_HANDOFF.md")
        )
        or (root / "docs" / "contracts").is_dir()
    )
    if (
        structural
        or (root / "TASK_STATUS.md").is_file()
        or (root / "TASK.md").is_file()
    ):
        return "ambiguous"
    return None


def choose_mode(root, risk):
    current = existing_mode(root)
    if current == "ambiguous":
        raise ValueError(
            "AMBIGUOUS_EXISTING_STRUCTURE: resolve existing files, markers, or manifest before writing"
        )
    if current:
        return current
    if risk == "high":
        return "full"
    count = 0
    excluded = {
        ".git",
        "node_modules",
        ".venv",
        "venv",
        "dist",
        "build",
        "__pycache__",
        ".harness-backup",
    }
    for _, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in excluded]
        count += len(files)
        if count > 20:
            return "standard"
    return "lite"


def templates(name, mode, ptype, risk):
    head = f"{MARKER}\n\nMode: {mode}\nProject type: {ptype}\nRisk level: {risk}\n"
    if mode == "lite":
        return {
            "TASK.md": head
            + f"""# {name} task\n\n## Task ID\n\nTASK-001\n\n## Goal\n\n<One observable outcome>\n\n## Non-goal\n\n<What this task will not change>\n\n## Acceptance\n\n- <Observable acceptance condition>\n\n## Verification\n\n- <Command and expected result>\n\n## Status\n\nTODO\n\n## Evidence\n\n<One JSON verification link, if DONE>\n\n## Notes\n\n<Assumptions, blocker, or ordinary reference links>\n"""
        }
    files = {
        "PROJECT_BRIEF.md": head
        + f"""# {name} project brief\n\n## Purpose\n\n<Confirmed problem and primary user flow>\n\n## MVP\n\n<Confirmed minimum outcome>\n\n## Non-goals\n\n<Explicitly out of scope>\n\n## Constraints and success measures\n\n<Platforms, quality, performance, security, compatibility, and acceptance>\n""",
        "TASK_STATUS.md": head
        + "# Task status\n\nThis is the authoritative task-state index.\n\n| ID | Status | Goal | Acceptance | Evidence / blocker |\n|---|---|---|---|---|\n",
        "PROJECT_STATE.md": head
        + "# Project state\n\nStatus: SCAFFOLD_CREATED; planning review required.\n\n- Updated: <date>\n- Active task: none\n- Checkpoint: none\n- Next authorized action: complete requirements review\n- External blockers: none known\n\nThis is navigation, not live proof.\n",
        "DECISIONS.md": head
        + "# Decisions\n\nRecord durable decisions and rationale.\n",
    }
    if mode == "full":
        files.update(
            {
                "AGENTS.md": head
                + "# Agent rules\n\n<Stable rules, boundaries, verification entry points, and generated-file policy>\n",
                "DEVELOPMENT_PLAN.md": head
                + "# Development plan\n\n<Phases, dependencies, and integration gates>\n",
                "ENVIRONMENT_HANDOFF.md": head
                + "# Environment handoff\n\n<Reproducible setup; never credentials>\n",
                "docs/sessions/README.md": head
                + "# Checkpoints\n\n<Checkpoint conventions>\n",
                "docs/evidence/README.md": head
                + "# Evidence\n\n<Verification records; never secrets>\n",
                "docs/contracts/README.md": head
                + "# Contracts\n\n<Interfaces, schemas, ownership, invariants>\n",
            }
        )
    return files


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(content)
        os.replace(temporary, path)
    except OSError as exc:
        # Do not delete unknown or computed paths after a failure; report the exact staging file.
        raise OSError(
            f"PARTIAL_SCAFFOLD: write failed at {path}; staging={temporary}; rerun after inspecting existing files: {exc}"
        ) from exc


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--project-name")
    parser.add_argument(
        "--mode", choices=("auto", "lite", "standard", "full"), default="auto"
    )
    parser.add_argument(
        "--project-type",
        choices=("software", "data", "infra", "docs", "prototype"),
        default="software",
    )
    parser.add_argument(
        "--risk-level", choices=("low", "medium", "high"), default="medium"
    )
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    return parser, args


def initialize():
    parser, args = parse_arguments()
    root = args.project_root.resolve()
    if not root.is_dir():
        parser.error(f"project root is not a directory: {root}")
    try:
        current = existing_mode(root)
        mode = choose_mode(root, args.risk_level) if args.mode == "auto" else args.mode
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
    if current == "ambiguous":
        parser.error(
            "AMBIGUOUS_EXISTING_STRUCTURE: resolve existing files, markers, or manifest before writing"
        )
    if (
        args.mode == "auto"
        and args.risk_level == "high"
        and current
        and current != "full"
    ):
        parser.error(
            "MODE_MIGRATION_REQUIRED: high risk recommends full; migrate existing harness explicitly"
        )
    if current and current != mode:
        parser.error(
            f"MODE_MIGRATION_REQUIRED: existing mode {current}; requested {mode}; --force cannot migrate modes"
        )
    planned = templates(
        args.project_name or root.name, mode, args.project_type, args.risk_level
    )
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_root = root / ".harness-backup" / stamp
    targets = [root / r for r in planned]
    for destination in targets:
        if not destination.resolve().is_relative_to(root) or not (
            backup_root / destination.relative_to(root)
        ).resolve().is_relative_to(root):
            parser.error(f"path escapes project root: {destination}")
        if destination.exists() and not destination.is_file():
            parser.error(f"target is not a regular file: {destination}")
    manifest_path = root / MANIFEST
    try:
        old_manifest = read_manifest(root)["files"]
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
    print(
        json.dumps(
            {
                "project_root": str(root),
                "mode": mode,
                "project_type": args.project_type,
                "risk_level": args.risk_level,
            },
            ensure_ascii=False,
        )
    )
    new_manifest = dict(old_manifest)
    for relative, content in planned.items():
        destination = root / relative
        if destination.exists():
            old = destination.read_text(encoding="utf-8", errors="replace")
            if not args.force:
                print(f"SKIP existing: {relative}")
                continue
            if MARKER not in old:
                print(f"PROTECT non-generated: {relative}")
                continue
            recorded = old_manifest.get(relative, {}).get("sha256")
            if not recorded or sha(destination) != recorded.lower():
                print(f"PROTECT modified-or-untracked-generated: {relative}")
                continue
            if not args.dry_run:
                (backup_root / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, backup_root / relative)
        if args.dry_run:
            print(f"WOULD WRITE: {relative}")
        else:
            atomic_write(destination, content)
            new_manifest[relative] = {"sha256": sha(destination)}
            print(f"WRITE: {relative}")
    if not args.dry_run:
        atomic_write(
            manifest_path,
            json.dumps(
                {"schema_version": 1, "mode": mode, "files": new_manifest},
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
        )
    print(
        "DRY RUN; no files changed"
        if args.dry_run
        else "STATE: SCAFFOLD_CREATED; planning review required"
    )
    return 0


def main():
    try:
        return initialize()
    except (OSError, RuntimeError) as exc:
        print(
            f"PARTIAL_SCAFFOLD: initialization stopped; review WRITE lines before retrying: {exc}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
