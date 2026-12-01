#!/usr/bin/env python3
"""Inspect a project without editing it; classification is a low-confidence hint."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


def command(args, cwd):
    try:
        p = subprocess.run(
            args,
            cwd=cwd,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=10,
        )
        return p.returncode, (p.stdout or p.stderr).rstrip("\r\n")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)


def classify(root):
    names = {p.name.lower() for p in root.iterdir()}
    if {"terraform", "ansible", "pulumi"} & names or "dockerfile" in names:
        return "infra", ["infrastructure marker found"], "medium"
    if {"notebooks", "datasets", "data"} & names:
        return "data", ["data/notebook directory found"], "medium"
    if {"mkdocs.yml", "docusaurus.config.js", "docs"} & names and not {
        "src",
        "app",
        "package.json",
    } & names:
        return "docs", ["documentation marker found"], "low"
    if {
        "package.json",
        "pom.xml",
        "build.gradle",
        "cargo.toml",
        "pyproject.toml",
        "requirements.txt",
        "src",
        "app",
    } & names:
        return "software", ["software/toolchain marker found"], "medium"
    return "prototype", ["no strong project marker found"], "low"


def inspect(root):
    result = {
        "project_root": str(root),
        "exists": root.exists(),
        "is_git": False,
        "dirty": None,
        "mode": "invalid",
    }
    if not root.is_dir():
        result.update(
            {
                "likely_project_type": None,
                "classification_confidence": "none",
                "classification_reasons": ["directory does not exist"],
            }
        )
        return result
    try:
        likely, reasons, risk = classify(root)
    except OSError as exc:
        result.update(
            {"mode": "protected", "error": str(exc), "likely_project_type": None}
        )
        return result
    result.update(
        {
            "likely_project_type": likely,
            "classification_confidence": "low",
            "classification_reasons": reasons,
            "suggested_risk_level": risk,
        }
    )
    result["tools"] = [
        n
        for n in (
            "pyproject.toml",
            "package.json",
            "gradlew",
            "build.gradle",
            "pom.xml",
            "Cargo.toml",
            "Dockerfile",
            "Makefile",
        )
        if (root / n).exists()
    ]
    code, top = command(["git", "rev-parse", "--show-toplevel"], root)
    if code:
        result["mode"] = "filesystem"
        return result
    result.update({"mode": "git", "is_git": True, "git_root": top})
    _, result["head"] = command(["git", "rev-parse", "--short", "HEAD"], root)
    _, result["branch"] = command(["git", "branch", "--show-current"], root)
    status_code, status = command(["git", "status", "--porcelain=v1"], root)
    if status_code:
        result.update(
            {
                "mode": "protected",
                "error": "Git status unavailable; inspect before editing",
            }
        )
        return result
    paths = [x[3:] for x in status.splitlines() if len(x) >= 4]
    result.update({"dirty": bool(paths), "uncommitted_paths": paths})
    if len(paths) > 20:
        result["mode"] = "protected"
    _, remotes = command(["git", "remote"], root)
    result["remotes"] = remotes.splitlines() if remotes else []
    result["remote_freshness"] = "not checked (no automatic network access)"
    _, worktrees = command(["git", "worktree", "list", "--porcelain"], root)
    result["worktree_count"] = len(re.findall(r"^worktree ", worktrees, re.M))
    result["has_submodules"] = (root / ".gitmodules").is_file()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    data = inspect(args.project_root.resolve())
    print(
        json.dumps(data, ensure_ascii=False, indent=2)
        if args.json
        else "\n".join(f"{k}: {v}" for k, v in data.items())
    )
    return 2 if data["mode"] == "invalid" else 0


if __name__ == "__main__":
    raise SystemExit(main())
