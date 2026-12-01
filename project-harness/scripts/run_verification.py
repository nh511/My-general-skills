#!/usr/bin/env python3
"""Run explicit checks with optional bounded diagnostics, never implicit shell."""

from __future__ import annotations

import argparse
import codecs
import datetime as dt
import json
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

FAILURE_CLASSES = (
    "IMPLEMENTATION_FAILURE",
    "VERIFICATION_FAILURE",
    "EXTERNAL_BLOCKER",
    "AUTHORIZATION_BLOCKER",
    "PRODUCT_DECISION_BLOCKER",
    "FLAKY_FAILURE",
    "TIMEOUT",
    "UNCLASSIFIED_FAILURE",
)
PATTERNS = (
    (re.compile(r"(?i)(authorization\s*:\s*bearer\s+)[^\s]+"), r"\1[REDACTED]"),
    (
        re.compile(r"(?i)((?:api[_-]?key|secret|token|password)\s*[=:]\s*)[^\s,;]+"),
        r"\1[REDACTED]",
    ),
    (re.compile(r"https?://[^/\s:@]+:[^@\s]+@"), "https://[REDACTED]@"),
    (
        re.compile(r"\b(?:sk-|ghp_|github_pat_)[A-Za-z0-9_\-]{12,}\b"),
        "[REDACTED_TOKEN]",
    ),
)


def redact(text):
    for pattern, replacement in PATTERNS:
        text = pattern.sub(replacement, text)
    return text


class OutputBuffer:
    """Fixed-sized byte buffers; no queue, full-log accumulation, or line reads."""

    def __init__(self, limit=4096):
        self.limit = limit
        self.head = b""
        self.tail = b""
        self.total = 0

    def add(self, data):
        self.total += len(data)
        self.head += data[: max(0, self.limit - len(self.head))]
        self.tail = (self.tail + data)[-self.limit :]

    def fields(self, name):
        # Decode before redaction, then enforce a byte bound on final fragments.
        def fragment(data):
            return (
                redact(data.decode("utf-8", errors="replace"))
                .encode("utf-8")[: self.limit]
                .decode("utf-8", errors="ignore")
            )

        return {
            name + "_head": fragment(self.head),
            name + "_tail": fragment(self.tail) if self.total > self.limit else "",
            name + "_bytes": self.total,
            name + "_truncated": self.total > self.limit,
        }


def source_identity(root):
    result = {"commit": None, "dirty": None, "clean_checkout_verified": False}
    try:
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        if head.returncode == 0:
            result["commit"] = head.stdout.strip()
            status = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
            )
            result["dirty"] = bool(status.stdout) if status.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        pass
    return result


def terminate(proc):
    """Best-effort tree cleanup, followed by direct-child kill/reap."""
    if os.name == "nt":
        try:
            subprocess.run(
                ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
        except (OSError, subprocess.TimeoutExpired):
            pass
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    if proc.poll() is None:
        proc.kill()
    proc.wait()


def run_command(command, root, timeout, capture):
    buffers = {"stdout": OutputBuffer(), "stderr": OutputBuffer()}
    settings = {"cwd": root, "start_new_session": os.name != "nt"}
    if os.name == "nt":
        settings["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    if capture:
        settings.update(stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        proc = subprocess.Popen(command, **settings)
    except OSError:
        return 127, "EXTERNAL_BLOCKER", buffers, []
    threads = []
    output_errors = []

    def pump(name):
        stream = getattr(proc, name)
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        destination = sys.stderr if name == "stderr" else sys.stdout
        try:
            while True:
                chunk = stream.read1(4096)
                if not chunk:
                    break
                buffers[name].add(chunk)
                text = decoder.decode(chunk)
                try:
                    destination.write(text)
                    destination.flush()
                except (OSError, UnicodeError):
                    # Keep draining to avoid deadlocking the child if the console closes.
                    if name not in output_errors:
                        output_errors.append(name)
            final = decoder.decode(b"", final=True)
            if final:
                try:
                    destination.write(final)
                    destination.flush()
                except (OSError, UnicodeError):
                    pass
        except (OSError, ValueError) as exc:
            output_errors.append(f"{name} read failed: {exc}")
        finally:
            stream.close()

    if capture:
        for name in buffers:
            thread = threading.Thread(target=pump, args=(name,), daemon=True)
            thread.start()
            threads.append(thread)
    automatic = None
    try:
        code = proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        automatic, code = "TIMEOUT", 124
        terminate(proc)
    except KeyboardInterrupt:
        automatic, code = "EXTERNAL_BLOCKER", 130
        terminate(proc)
    for thread in threads:
        thread.join(timeout=2)
    if any(thread.is_alive() for thread in threads):
        # Descendants may still hold pipes even after the direct process exits.
        terminate(proc)
        for thread in threads:
            thread.join(timeout=2)
        output_errors.append(
            "descendant pipe cleanup required; capture may be incomplete"
        )
    return code, automatic, buffers, output_errors


def publish_evidence(path, record):
    """Publish complete JSON without replacement; fail closed without hardlink support."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="\n",
        dir=path.parent,
        prefix=".harness-evidence-",
        suffix=".tmp",
        delete=False,
    ) as stream:
        staging = Path(stream.name)
        json.dump(record, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    # Unlike os.replace, link fails if a command/concurrent run created the target.
    try:
        os.link(staging, path)
    except OSError as exc:
        raise OSError(
            f"EVIDENCE_PUBLISH_FAILED: target was not replaced; complete staging={staging}: {exc}"
        ) from exc
    # staging is the exact file created above in the verified evidence directory.
    try:
        staging.unlink()
    except OSError as exc:
        print(
            f"EVIDENCE_CLEANUP_WARNING: evidence published; staging={staging}: {exc}",
            file=sys.stderr,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--risk-level", choices=("low", "medium", "high"), default="medium"
    )
    parser.add_argument("--failure-class", choices=FAILURE_CLASSES)
    parser.add_argument("--capture-output", action="store_true")
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", args.task):
        parser.error("task must be a safe ID")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("timeout must be finite and positive")
    command = (
        args.command[1:] if args.command and args.command[0] == "--" else args.command
    )
    if not command:
        parser.error("provide a command after --")
    if re.search(
        r"(?i)(?:--?(?:password|token|api[-_]key|secret)(?:=|\s)|https?://[^/\s]+@|(?:sk-|ghp_|github_pat_)[A-Za-z0-9_-]{12,})",
        " ".join(command),
    ):
        parser.error(
            "credential-like command argument; use environment or credential store"
        )
    root = args.project_root.resolve()
    if not root.is_dir():
        parser.error("project root must be an existing directory")
    started = dt.datetime.now(dt.timezone.utc)
    rel = (
        args.evidence
        or Path("docs/evidence")
        / f'{args.task}-{started.strftime("%Y%m%d-%H%M%S-%f")}.json'
    )
    evidence = (root / rel).resolve()
    if not evidence.is_relative_to(root) or evidence.suffix.lower() != ".json":
        parser.error("evidence must be a JSON file inside the project")
    if evidence.exists():
        parser.error("evidence already exists")
    baseline = source_identity(root)
    code, automatic, buffers, warnings = run_command(
        command, root, args.timeout, args.capture_output
    )
    failure = (
        (automatic or args.failure_class or "UNCLASSIFIED_FAILURE") if code else None
    )
    record = {
        "schema_version": 3,
        "task": args.task,
        "risk_level": args.risk_level,
        "command": [redact(x) for x in command],
        "working_directory": str(root),
        "started_at": started.isoformat(),
        "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "exit_code": code,
        "passed": code == 0,
        "failure_class": failure,
        "failure_class_source": (
            "automatic"
            if automatic
            else ("user" if args.failure_class and code else "default")
        ),
        "source": baseline,
        "output_captured": args.capture_output,
        "runner_python": sys.version.split()[0],
        "capture_complete": (
            (not warnings and automatic is None) if args.capture_output else None
        ),
        "output_incomplete_reason": (
            ("forced_termination" if automatic else "capture_warning")
            if args.capture_output and (warnings or automatic)
            else None
        ),
        "tree_cleanup": (
            "best_effort"
            if automatic or any("pipe" in w for w in warnings)
            else "not_needed"
        ),
        "publication_status": "published",
        "limitations": [
            "Execution evidence is not product acceptance or a signed audit trail.",
            "Console output is not redacted; saved fragments use heuristic redaction.",
            "Fragments can omit context, and a tail can start within a secret. Review before sharing.",
            "Tree termination is best effort, not a security boundary.",
        ],
        "capture_warnings": warnings,
    }
    if args.capture_output:
        for name, buffer in buffers.items():
            record.update(buffer.fields(name))
    try:
        publish_evidence(evidence, record)
    except OSError as exc:
        print(
            f"EVIDENCE_PUBLISH_FAILED: command completed with exit_code={code}; evidence was not published: {exc}",
            file=sys.stderr,
        )
        print(
            json.dumps(
                {
                    "publication_status": "failed",
                    "command_exit_code": code,
                    "passed": code == 0,
                    "evidence": str(evidence),
                    "error": str(exc),
                },
                ensure_ascii=False,
            )
        )
        return 1
    print(
        json.dumps(
            {"passed": code == 0, "exit_code": code, "evidence": str(evidence)},
            ensure_ascii=False,
        )
    )
    return code if 0 <= code <= 255 else 1


if __name__ == "__main__":
    raise SystemExit(main())
