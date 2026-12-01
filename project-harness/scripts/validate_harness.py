#!/usr/bin/env python3
"""Check harness structure (default) or execution readiness (--strict). Never run commands."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from harness_manifest import manifest_target

STATUSES = {"TODO", "IN_PROGRESS", "REVIEW", "DONE", "BLOCKED"}
STANDARD = ("PROJECT_BRIEF.md", "TASK_STATUS.md", "PROJECT_STATE.md", "DECISIONS.md")
FULL = (
    "AGENTS.md",
    "DEVELOPMENT_PLAN.md",
    "ENVIRONMENT_HANDOFF.md",
    "docs/sessions/README.md",
    "docs/evidence/README.md",
    "docs/contracts/README.md",
)
PLACEHOLDER = re.compile(r"<(?![!/])[^>\n]{2,}>")
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
SECRET = re.compile(
    r"(?i)(?:api[_-]?key|secret|token|password)\s*[:=]\s*[\"']?([A-Za-z0-9_./+\-=]{12,})"
)


def issue(code: str, message: str, **context: object) -> dict:
    return {"code": code, "message": message, **context}


def section(text: str, name: str) -> str:
    match = re.search(rf"^## {re.escape(name)}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1).strip() if match else ""


def table_tasks(text: str) -> tuple[list[dict], list[dict]]:
    tasks, errors = [], []
    inside = False
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip().startswith("|"):
            inside = False
            continue
        row = line.strip()[1:]
        if row.endswith("|") and not row.endswith("\\|"):
            row = row[:-1]
        parts = [p.strip() for p in re.split(r"(?<!\\)\|", row)]
        if parts[:2] == ["ID", "Status"]:
            inside = True
            continue
        if not inside or all(re.fullmatch(r"[-: ]+", p) for p in parts):
            continue
        if len(parts) != 5:
            errors.append(
                issue(
                    "MALFORMED_TASK_ROW",
                    "expected five columns; escape literal pipes",
                    line=number,
                )
            )
            continue
        task = dict(zip(("id", "status", "goal", "acceptance", "evidence"), parts))
        task["line"] = number
        tasks.append(task)
    return tasks, errors


def local_target(root: Path, base: Path, raw: str) -> Path | None:
    raw = raw.strip().strip("<>")
    if raw.startswith("#") or urlsplit(raw).scheme or raw.startswith("//"):
        return None
    path = (base / unquote(raw.split("#", 1)[0])).resolve()
    if not path.is_relative_to(root):
        raise ValueError("reference escapes project root")
    return path


def read_utf8(path):
    try:
        return path.read_text(encoding="utf-8-sig"), None
    except (UnicodeError, OSError) as exc:
        return None, str(exc)


def check_evidence(data, strict=False):
    if not isinstance(data, dict):
        return "evidence must be an object"
    if type(data.get("passed")) is not bool or type(data.get("exit_code")) is not int:
        return "passed must be bool; exit_code must be int (not bool or float)"
    if strict:
        if type(data.get("schema_version")) is not int:
            return "schema_version must be int"
        command = data.get("command")
        if (
            not isinstance(command, list)
            or not command
            or not all(isinstance(x, str) for x in command)
        ):
            return "command must be a nonempty string list"
        for key in ("task", "working_directory", "started_at", "finished_at"):
            if not isinstance(data.get(key), str) or not data[key].strip():
                return key + " must be a nonempty string"
        try:
            from datetime import datetime

            start = datetime.fromisoformat(data["started_at"])
            end = datetime.fromisoformat(data["finished_at"])
            if start.tzinfo is None or end.tzinfo is None or end < start:
                return "timestamps need timezones and correct order"
        except (ValueError, TypeError):
            return "timestamps must be ISO-8601"
    return None


BLOCKED_FIELD = re.compile(
    r"(?im)(?:^|[;；\n])\s*(?:[-*]\s+)?"
    r"(?P<label>reason|next\s+action|原因|阻塞原因|下一步动作|下一步|后续动作)"
    r"[ \t]*[:：][ \t]*"
)


def blocked_fields(text: str) -> dict[str, str]:
    """Parse bounded fields without attempting natural-language understanding."""
    matches = list(BLOCKED_FIELD.finditer(text))
    fields = {}
    for index, match in enumerate(matches):
        label = re.sub(r"\s+", " ", match["label"].lower())
        key = "reason" if label in {"reason", "原因", "阻塞原因"} else "action"
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        value = re.split(r"[;；\n]", text[match.end() : end], maxsplit=1)[0].strip()
        fields.setdefault(key, value)
    return fields


def unclear_blocked_action(text: str) -> bool:
    action = blocked_fields(text).get("action", "")
    action = (
        re.sub(r"\s+", " ", action).strip().strip("`*_ \t.,!?。！？，；;").casefold()
    )
    return action in {
        "",
        "-",
        "pending",
        "wait",
        "waiting",
        "later",
        "unknown",
        "tbd",
        "todo",
        "n/a",
        "none",
        "待定",
        "等待",
        "稍后",
        "未知",
        "未定",
        "无",
        "待处理",
    }


def has_blocked_fields(text: str) -> bool:
    fields = blocked_fields(text)
    return bool(fields.get("reason") and fields.get("action"))


def manifest_issues(root, mode, strict):
    if not strict and mode != "full":
        return []
    path = root / ".harness-manifest.json"
    try:
        if not path.resolve().is_relative_to(root):
            return [issue("MANIFEST_PATH_ESCAPE", "manifest path escapes root")]
        if not path.exists() and not path.is_symlink():
            return [issue("MANIFEST_MISSING", "harness manifest is missing")]
        if not path.is_file():
            return [issue("MANIFEST_INVALID", "manifest is not a regular file")]
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, RuntimeError, UnicodeError, ValueError) as exc:
        return [issue("MANIFEST_INVALID", str(exc))]
    if not isinstance(data, dict) or not isinstance(data.get("files"), dict):
        return [issue("MANIFEST_INVALID", "manifest schema is invalid")]
    version = data.get("schema_version")
    if type(version) is not int or version != 1:
        return [
            issue(
                "MANIFEST_VERSION_UNSUPPORTED",
                "supported manifest schema_version is integer 1",
            )
        ]
    declared_mode = data.get("mode")
    if not isinstance(declared_mode, str) or declared_mode not in {
        "lite",
        "standard",
        "full",
    }:
        return [issue("MANIFEST_INVALID", "manifest requires a supported mode")]
    problems = []
    if declared_mode != mode:
        problems.append(
            issue(
                "MANIFEST_MODE_MISMATCH",
                "manifest mode differs from detected mode",
                expected=mode,
                actual=declared_mode,
            )
        )
    listed = set(data["files"])
    for relative, entry in data["files"].items():
        try:
            target = manifest_target(root, relative)
        except (ValueError, OSError, RuntimeError) as exc:
            problems.append(issue("MANIFEST_PATH_INVALID", str(exc), path=relative))
            continue
        if (
            not isinstance(entry, dict)
            or not isinstance(entry.get("sha256"), str)
            or re.fullmatch(r"[0-9a-fA-F]{64}", entry["sha256"]) is None
        ):
            problems.append(
                issue(
                    "MANIFEST_INVALID",
                    "sha256 must be a 64-digit hexadecimal string",
                    path=relative,
                )
            )
            continue
        if not target.is_file():
            problems.append(
                issue(
                    "MANIFEST_FILE_MISSING",
                    "manifest file is missing or is not regular",
                    path=relative,
                )
            )
            continue
        try:
            digest = hashlib.sha256()
            with target.open("rb") as stream:
                for chunk in iter(lambda: stream.read(65536), b""):
                    digest.update(chunk)
        except OSError as exc:
            problems.append(issue("MANIFEST_FILE_UNREADABLE", str(exc), path=relative))
            continue
        if digest.hexdigest() != entry["sha256"].lower():
            problems.append(
                issue(
                    "MANIFEST_HASH_MISMATCH",
                    "file changed since generation; overwrite protection remains active",
                    path=relative,
                )
            )
    # Restrict discovery to known management documents, not the entire repository.
    for relative in ("TASK.md",) + STANDARD + FULL:
        target = root / relative
        if (
            relative not in listed
            and target.is_file()
            and target.resolve().is_relative_to(root)
        ):
            text, error = read_utf8(target)
            if not error and "<!-- project-harness: generated-template -->" in text:
                problems.append(
                    issue(
                        "UNTRACKED_GENERATED_FILE",
                        "generated document lacks overwrite-protection baseline",
                        path=relative,
                    )
                )
    return problems


def _validate(root: Path, strict: bool = False, mode: str = "auto") -> dict:
    root = root.resolve()
    errors, warnings = [], []

    def add(code, message, *, readiness=False, **context):
        (warnings if readiness and not strict else errors).append(
            issue(code, message, **context)
        )

    if not root.is_dir():
        return {
            "valid": False,
            "mode": mode,
            "errors": [issue("MISSING_ROOT", "project root is not a directory")],
            "warnings": [],
        }
    task_path = root / "TASK_STATUS.md"
    if (root / "TASK.md").is_file() and task_path.is_file():
        return {
            "valid": False,
            "state": "conflict",
            "mode": "conflict",
            "errors": [
                issue(
                    "MIXED_HARNESS_RECORDS",
                    "TASK.md and TASK_STATUS.md coexist; resolve explicitly",
                )
            ],
            "warnings": [],
        }
    if mode == "auto":
        if not (root / "TASK.md").is_file() and not task_path.is_file():
            return {
                "valid": not strict,
                "state": "uninitialized",
                "mode": "uninitialized",
                "strict": strict,
                "errors": (
                    []
                    if not strict
                    else [
                        issue(
                            "UNINITIALIZED_PROJECT",
                            "No harness found; initialize the target project first",
                        )
                    ]
                ),
                "warnings": (
                    []
                    if strict
                    else [
                        issue(
                            "UNINITIALIZED_PROJECT",
                            "No harness found; initialize the target project first",
                        )
                    ]
                ),
                "next_action": "run init_harness.py <project-root>",
            }
        mode = (
            "lite"
            if (root / "TASK.md").is_file() and not task_path.is_file()
            else "standard"
        )
        try:
            index_text = (
                task_path.read_text(encoding="utf-8-sig") if task_path.is_file() else ""
            )
        except (UnicodeError, OSError):
            return {
                "valid": False,
                "mode": "unknown",
                "errors": [
                    issue("UNREADABLE_DOCUMENT", "task index must be readable UTF-8")
                ],
                "warnings": [],
            }
        if task_path.is_file() and re.search(r"^Mode: full$", index_text, re.M):
            mode = "full"
        elif (root / "DEVELOPMENT_PLAN.md").is_file() and task_path.is_file():
            mode = "full"
    required = (
        ("TASK.md",) if mode == "lite" else STANDARD + (FULL if mode == "full" else ())
    )
    for rel in required:
        if not (root / rel).is_file():
            add("MISSING_FILE", f"missing {rel}", path=rel)
    managed = {root / p for p in required if (root / p).is_file()}
    for directory in ("docs/sessions", "docs/evidence", "docs/contracts"):
        d = root / directory
        if d.is_dir() and d.resolve().is_relative_to(root):
            managed.update(
                p for p in d.rglob("*.md") if p.resolve().is_relative_to(root)
            )
    texts = {}
    for path in sorted(managed):
        if not path.resolve().is_relative_to(root):
            add("PATH_ESCAPE", "managed document escapes root", path=str(path))
            continue
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (UnicodeError, OSError):
            add(
                "UNREADABLE_DOCUMENT",
                "document must be readable UTF-8",
                path=str(path.relative_to(root)),
            )
            continue
        if "\ufffd" in text:
            add(
                "ENCODING_REPLACEMENT_CHARACTER",
                "replacement character found",
                path=str(path.relative_to(root)),
            )
        texts[path] = text
        # Ignore comments; generic HTML tags are not treated as template fields.
        cleaned = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        for match in PLACEHOLDER.finditer(cleaned):
            value = match.group(0)
            if value in {"<br>", "<details>", "<summary>"}:
                continue
            add(
                "PLACEHOLDER",
                "unresolved template placeholder",
                readiness=True,
                path=str(path.relative_to(root)),
                value=value,
            )
        for raw in LINK.findall(text):
            try:
                target = local_target(root, path.parent, raw)
                if target is not None and not target.exists():
                    add(
                        "BROKEN_LINK",
                        "local link does not exist",
                        path=str(path.relative_to(root)),
                        link=raw,
                    )
            except ValueError:
                add(
                    "PATH_ESCAPE",
                    "local link escapes root",
                    path=str(path.relative_to(root)),
                    link=raw,
                )
        if SECRET.search(text) and "<" not in (SECRET.search(text).group(1)):
            add(
                "POSSIBLE_SECRET",
                "possible secret (value omitted); inspect before sharing",
                path=str(path.relative_to(root)),
            )
    if mode == "lite":
        text = texts.get(root / "TASK.md", "")
        for name in ("Goal", "Non-goal", "Acceptance", "Verification", "Status"):
            value = section(text, name)
            if not value or PLACEHOLDER.search(value):
                add(
                    "MISSING_" + name.upper().replace("-", "_"),
                    f"TASK.md needs {name}",
                    readiness=True,
                )
        status = section(text, "Status")
        if status and status not in STATUSES:
            add("INVALID_STATUS", "TASK.md has an unsupported status")
        notes = section(text, "Notes")
        has_evidence_section = bool(re.search(r"^## Evidence\s*$", text, re.M))
        evidence_text = section(text, "Evidence") if has_evidence_section else notes
        if status == "DONE":
            links = [
                raw
                for raw in LINK.findall(evidence_text)
                if raw.strip().strip("<>").lower().split("#", 1)[0].endswith(".json")
            ]
            usable = False
            if not links:
                add(
                    "DONE_WITHOUT_EVIDENCE",
                    "DONE needs a linked verification record",
                    readiness=True,
                )
            for raw in links:
                try:
                    target = local_target(root, root, raw)
                    if target and target.suffix.lower() == ".json" and target.is_file():
                        try:
                            data = json.loads(target.read_text(encoding="utf-8-sig"))
                            usable = True
                            problem = check_evidence(data, strict)
                            if problem:
                                add("INVALID_EVIDENCE_SCHEMA", problem)
                            elif (
                                data.get("exit_code") != 0
                                or data.get("passed") is not True
                                or (
                                    section(text, "Task ID")
                                    and data.get("task") != section(text, "Task ID")
                                )
                            ):
                                add(
                                    "EVIDENCE_MISMATCH",
                                    "Lite evidence does not support DONE",
                                )
                        except (
                            ValueError,
                            OSError,
                            UnicodeError,
                            json.JSONDecodeError,
                        ):
                            add("INVALID_EVIDENCE", "Lite evidence is unreadable")
                except ValueError:
                    add("PATH_ESCAPE", "Lite evidence escapes root")
            if links and not usable:
                add(
                    "DONE_WITHOUT_EVIDENCE",
                    "DONE evidence must resolve to a JSON verification record",
                    readiness=True,
                )
        if status == "BLOCKED":
            if not notes or PLACEHOLDER.search(notes):
                add(
                    "BLOCKED_WITHOUT_REASON",
                    "BLOCKED needs reason and next external action",
                    readiness=True,
                )
            elif strict and not has_blocked_fields(notes):
                add(
                    "BLOCKED_WITHOUT_ACTION",
                    "Strict BLOCKED Notes must state reason: and next action:",
                )
            elif strict and unclear_blocked_action(notes):
                add(
                    "BLOCKED_ACTION_UNCLEAR",
                    "Strict BLOCKED next action is too vague to resume work",
                )
    elif task_path in texts:
        tasks, row_errors = table_tasks(texts[task_path])
        errors.extend(row_errors)
        if not tasks:
            add("NO_TASKS", "task table has no tasks", readiness=True)
        seen = set()
        for task in tasks:
            ident, status = task["id"], task["status"]
            if ident in seen:
                add("DUPLICATE_TASK_ID", "duplicate task ID", task=ident)
            seen.add(ident)
            if not ident or PLACEHOLDER.search(ident):
                add("MISSING_TASK_ID", "task needs a real ID", readiness=True)
            if status not in STATUSES:
                add("INVALID_STATUS", "unsupported status", task=ident)
            for field in ("goal", "acceptance"):
                if not task[field] or PLACEHOLDER.search(task[field]):
                    add(
                        "MISSING_" + field.upper(),
                        f"task needs {field}",
                        readiness=True,
                        task=ident,
                    )
            evidence = task["evidence"]
            empty = (
                not evidence
                or evidence.lower() in {"none", "n/a", "-"}
                or PLACEHOLDER.search(evidence)
            )
            if status == "DONE":
                links = LINK.findall(evidence)
                usable_evidence = False
                if empty or not links:
                    add(
                        "DONE_WITHOUT_EVIDENCE",
                        "DONE needs a linked verification record",
                        readiness=True,
                        task=ident,
                    )
                for raw in links:
                    try:
                        target = local_target(root, root, raw)
                        if (
                            target
                            and target.suffix.lower() == ".json"
                            and target.is_file()
                        ):
                            try:
                                data = json.loads(
                                    target.read_text(encoding="utf-8-sig")
                                )
                                usable_evidence = True
                                problem = check_evidence(data, strict)
                                if problem:
                                    add("INVALID_EVIDENCE_SCHEMA", problem, task=ident)
                                elif (
                                    data.get("task") != ident
                                    or data.get("exit_code") != 0
                                    or data.get("passed") is not True
                                ):
                                    add(
                                        "EVIDENCE_MISMATCH",
                                        "evidence task/result does not support DONE",
                                        task=ident,
                                    )
                            except (
                                ValueError,
                                OSError,
                                UnicodeError,
                                json.JSONDecodeError,
                            ):
                                add(
                                    "INVALID_EVIDENCE",
                                    "evidence is unreadable or outside project",
                                    task=ident,
                                )
                    except ValueError:
                        add("PATH_ESCAPE", "evidence escapes root", task=ident)
                if links and not usable_evidence:
                    add(
                        "DONE_WITHOUT_EVIDENCE",
                        "DONE evidence links must resolve to a JSON verification record",
                        readiness=True,
                        task=ident,
                    )
            if status == "BLOCKED":
                if empty:
                    add(
                        "BLOCKED_WITHOUT_REASON",
                        "BLOCKED needs reason and next external action",
                        readiness=True,
                        task=ident,
                    )
                elif strict and not has_blocked_fields(evidence):
                    add(
                        "BLOCKED_WITHOUT_ACTION",
                        "Strict BLOCKED evidence must state reason and next action",
                        task=ident,
                    )
                elif strict and unclear_blocked_action(evidence):
                    add(
                        "BLOCKED_ACTION_UNCLEAR",
                        "Strict BLOCKED next action is too vague to resume work",
                        task=ident,
                    )
        state = texts.get(root / "PROJECT_STATE.md", "")
        for status in STATUSES:
            count = sum(t["status"] == status for t in tasks)
            match = re.search(rf"^-\s*{status}:\s*(\d+)\s*$", state, re.M)
            if match and int(match[1]) != count:
                add(
                    "STATUS_COUNT_MISMATCH",
                    "state count differs from task table",
                    status=status,
                    expected=count,
                )
        active = re.search(r"^-\s*(?:Active task|Task):\s*(\S+)", state, re.M)
        if active and active[1].lower() != "none" and active[1] not in seen:
            add(
                "UNKNOWN_ACTIVE_TASK",
                "active task absent from task table",
                task=active[1],
            )
        checkpoint = re.search(r"^-\s*Checkpoint:\s*(.+)", state, re.M)
        if checkpoint and checkpoint[1].strip().lower() != "none":
            raw = checkpoint[1].strip()
            raw = LINK.findall(raw)[0] if LINK.findall(raw) else raw.strip("`")
            try:
                target = local_target(root, root, raw)
                if target is None or not target.is_file():
                    add("MISSING_CHECKPOINT", "checkpoint file does not exist")
                else:
                    checkpoint_text, checkpoint_error = read_utf8(target)
                    if checkpoint_error:
                        add(
                            "UNREADABLE_CHECKPOINT",
                            checkpoint_error,
                            path=str(target.relative_to(root)),
                        )
                    elif (
                        active
                        and active[1].lower() != "none"
                        and not re.search(
                            r"(?<![\w.-])" + re.escape(active[1]) + r"(?![\w.-])",
                            checkpoint_text or "",
                        )
                    ):
                        add(
                            "CHECKPOINT_TASK_MISMATCH",
                            "checkpoint does not identify active task",
                        )
            except ValueError:
                add("PATH_ESCAPE", "checkpoint escapes root")
        elif mode == "full" and any(
            t["status"] in {"REVIEW", "DONE", "BLOCKED"} for t in tasks
        ):
            add(
                "MISSING_CHECKPOINT",
                "Full handoff/review needs a checkpoint",
                readiness=True,
            )
    if mode not in {"uninitialized", "conflict", "unknown"}:
        for problem in manifest_issues(root, mode, strict):
            (
                warnings
                if problem["code"]
                in {
                    "MANIFEST_HASH_MISMATCH",
                    "MANIFEST_MISSING",
                    "UNTRACKED_GENERATED_FILE",
                }
                else errors
            ).append(problem)
    return {
        "valid": not errors,
        "mode": mode,
        "strict": strict,
        "errors": errors,
        "warnings": warnings,
    }


def validate(root: Path, strict: bool = False, mode: str = "auto") -> dict:
    """Return structured diagnostics for filesystem/path errors, never a CLI traceback."""
    try:
        return _validate(root, strict, mode)
    except (OSError, RuntimeError, ValueError) as exc:
        return {
            "valid": False,
            "mode": mode,
            "strict": strict,
            "errors": [issue("VALIDATION_IO_ERROR", str(exc))],
            "warnings": [],
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="readiness check; fail on placeholders or incomplete acceptance",
    )
    parser.add_argument(
        "--mode", choices=("auto", "lite", "standard", "full"), default="auto"
    )
    args = parser.parse_args()
    result = validate(args.project_root, args.strict, args.mode)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            "Harness validation passed"
            if result["valid"]
            else "Harness validation failed"
        )
        for item in result["errors"] + result["warnings"]:
            print(f"- {item['code']}: {item['message']}")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
