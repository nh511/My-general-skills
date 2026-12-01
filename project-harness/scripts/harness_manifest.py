"""Shared manifest schema and path checks used before reading or writing baselines."""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath, PureWindowsPath

MANIFEST = ".harness-manifest.json"
MODES = {"lite", "standard", "full"}


def manifest_target(root: Path, relative: str) -> Path:
    """Accept canonical project-relative POSIX paths on every host platform."""
    if (
        not isinstance(relative, str)
        or not relative
        or any(c in relative for c in ("\\", ":", "\0"))
    ):
        raise ValueError(
            "manifest paths must be canonical project-relative POSIX paths"
        )
    path = PurePosixPath(relative)
    if (
        path.is_absolute()
        or PureWindowsPath(relative).drive
        or any(part in {".", ".."} for part in relative.split("/"))
        or path.as_posix() != relative
    ):
        raise ValueError(
            "manifest path must not be absolute, noncanonical, or traversing"
        )
    target = (root / relative).resolve()
    if not target.is_relative_to(root):
        raise ValueError("manifest path escapes root")
    return target


def read_manifest(root: Path) -> dict:
    """Load an optional manifest; reject unsafe or unsupported baselines."""
    path = root / MANIFEST
    if not path.resolve().is_relative_to(root):
        raise ValueError("INVALID_MANIFEST: path escapes project root")
    if not path.exists() and not path.is_symlink():
        return {"schema_version": 1, "mode": None, "files": {}}
    if not path.is_file():
        raise ValueError("INVALID_MANIFEST: not a regular file")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise ValueError(f"INVALID_MANIFEST: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("files"), dict):
        raise ValueError("INVALID_MANIFEST: invalid schema")
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError("INVALID_MANIFEST: supported schema_version is integer 1")
    if not isinstance(data.get("mode"), str) or data["mode"] not in MODES:
        raise ValueError("INVALID_MANIFEST: invalid mode")
    for relative, entry in data["files"].items():
        try:
            manifest_target(root, relative)
        except (ValueError, OSError, RuntimeError) as exc:
            raise ValueError(f"INVALID_MANIFEST: {exc}") from exc
        if (
            not isinstance(entry, dict)
            or not isinstance(entry.get("sha256"), str)
            or re.fullmatch(r"[0-9a-fA-F]{64}", entry["sha256"]) is None
        ):
            raise ValueError(f"INVALID_MANIFEST: invalid SHA-256 for {relative}")
    return data
