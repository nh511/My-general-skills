# Project Harness Skill — enhanced

This version combines a concise repository workflow with executable safeguards: right-sized Lite/Standard/Full modes, preflight inspection, safe scaffolding, strict structural validation, and recorded verification evidence.

## Current Release

The repository's canonical skill is `project-harness/`. The directory name is intentionally unchanged so existing Codex references continue to use `$project-harness`.

This iteration adds:

- Lite, Standard, Full, and Auto workflows;
- Git/filesystem/protected preflight inspection;
- manifest-backed SHA-256 protection for generated files;
- strict task, evidence, checkpoint, and BLOCKED-state validation;
- bounded stdout/stderr capture with failure classification;
- atomic, non-overwriting evidence publication;
- Web, Android, Unreal Engine, and multi-agent guidance.


## Use

```powershell
python project-harness/scripts/preflight.py <project> --json
python project-harness/scripts/init_harness.py <project> --mode auto --dry-run
python project-harness/scripts/init_harness.py <project> --mode lite --project-type prototype --risk-level low
python project-harness/scripts/validate_harness.py <project> --json
python project-harness/scripts/validate_harness.py <project> --strict --json
python project-harness/scripts/run_verification.py --task TASK-001 --project-root <project> --risk-level medium -- python -m unittest
```

`validate_harness.py` checks structure and evidence references; it does not execute commands. `--strict` treats unresolved placeholders and incomplete acceptance as failures, so a fresh scaffold should be reviewed before strict validation. `run_verification.py` executes only the explicit command after `--` and writes a new JSON record under `docs/evidence/`. It does not prove product acceptance by itself.

## Modes

## Install In Codex

Copy the `project-harness/` directory to:

```text
<CODEX_HOME>/skills/project-harness/
```

On Windows, the usual destination is:

```text
C:\Users\<username>\.codex\skills\project-harness\
```

Restart or open a new Codex conversation after installation. The skill is explicitly invoked with `$project-harness`; implicit invocation is disabled.


- **Lite**: creates only `TASK.md` with a Task ID; suitable for a bounded, reversible change.
- **Standard**: creates the core project brief, task status, state, and decisions.
- **Full**: adds stable rules, development plan, checkpoints, evidence, contracts, and environment handoff.
- **Auto**: recommends a mode from existing structure and risk; review the result before writing. Existing Standard/Full/Lite modes cannot be changed with `--force`; use an explicit migration plan.

Use the smallest mode that preserves safety. If the project has substantial user changes, preflight may identify protected mode; inspect before editing. A non-Git project is supported in filesystem mode, but cannot claim commits, branches, remotes, or clean-checkout evidence.

## Safety

Initialization is scaffolding, not completed planning. `.harness-manifest.json` stores SHA-256 baselines. Existing files are skipped by default; `--force` only replaces marked files whose manifest baseline still matches, then creates a timestamped backup. Edited or untracked generated files are protected. Keep the manifest with the harness; legacy marker-only files are not silently adopted. Single-file writes use atomic replacement, but the complete initialization is not a multi-file transaction; inspect any `PARTIAL_SCAFFOLD` error before retrying. Paths are checked to remain inside the project root. Do not overwrite user work, publish secrets, force-push, or claim DONE without current acceptance evidence.

## Requirements and tests

Python 3.10+; standard library only. Git is optional. Install by copying only the `project-harness` directory into the host's skills directory; loading behavior is host-specific and has not been tested in a live Codex session.

```powershell
python -B -m unittest discover -s project-harness/tests -v
python -m compileall -q project-harness/scripts
```

Local Windows verification: 78 tests passed. Basic Ruff static checks and syntax checks passed. CI is configured for Windows/Linux and Python 3.10/3.12 but has not been executed on GitHub here. Compile checks may create caches; `.gitignore` excludes them. Developer checks use `python -m pip install ruff==0.17.6` and `python -m ruff check --no-cache project-harness`; Ruff is not a runtime dependency. Keep the complete `scripts/` directory together: `harness_manifest.py` is the shared schema/path helper used by initialization and validation.

Evidence JSON is intended to be versioned after review, not globally ignored. Keep raw logs, secrets, and bulky diagnostics out of Git. Normal validation requires boolean `passed` and integer (not bool/float) `exit_code`; `--strict` additionally requires schema version, a nonempty command list, task, working directory, and ordered timezone-aware timestamps. Lite compares evidence task identity when Task ID is present; new templates include it. Old Lite files without Task ID retain weaker identity checking until manually upgraded.

Capture uses fixed 4096-byte reads and per-stream fixed-size byte buffers, no unbounded log queue or line accumulation. Console stdout/stderr remain separate and unredacted; saved fragments receive heuristic redaction and a 4096-byte cap. Truncated fragments can omit redaction context: review them before sharing. Process-tree cleanup on timeout is best effort, not containment.

On Windows, explicitly use the executable suitable for the command (for example `npm.cmd` rather than relying on shell alias resolution). Commands run without an implicit shell. Evidence stores command arguments, so never pass credentials on the command line. By default command output stays in the terminal and is not saved; add `--capture-output` to save redacted head/tail fragments of at most 4KB each. Failure classes are `IMPLEMENTATION_FAILURE`, `VERIFICATION_FAILURE`, `EXTERNAL_BLOCKER`, `AUTHORIZATION_BLOCKER`, `PRODUCT_DECISION_BLOCKER`, `FLAKY_FAILURE`, `TIMEOUT`, and `UNCLASSIFIED_FAILURE`; a user-supplied class is a diagnosis, not automatic proof. Uninitialized projects report `state: uninitialized`; normal inspection returns exit code 0 for status discovery, while `--strict` returns failure until initialized.

Review `CHANGELOG.md` for provenance, safety limits, and known limitations. Evidence is not signed, may be edited, and does not automatically establish freshness or product acceptance.

## Evidence layout and publication

New Lite templates separate `## Evidence` (JSON verification links) from `## Notes` (assumptions, blockers, ordinary references). An explicitly empty Evidence section is not filled from Notes. Legacy Lite documents without that section may still use JSON links in Notes. Mixed Lite/Standard task records are reported as `MIXED_HARNESS_RECORDS`. Legacy Full projects with a task index and development plan are recognized without a Mode marker.

Short captured output is stored only in `*_head`; `*_tail` is empty unless output exceeds the buffer limit. Before execution, obvious `sk-`, `ghp_`, and `github_pat_` credential-shaped arguments are rejected; this is heuristic, not a comprehensive secret detector.

Evidence is written and flushed to a same-directory staging file, then published through an exclusive hard link. Filesystems without hard-link support fail closed and retain the complete staging path for recovery. No existing file is replaced. Review `.harness-evidence-*.tmp` before manually recovering or deleting it. This repository ignores those temporary files; the tool does not automatically edit the managed project's `.gitignore`, so add the same ignore pattern there when appropriate.

Strict/Full validation also checks manifest schema version `1`, supported mode, canonical project-relative POSIX paths, 64-hex SHA-256 format, listed file existence, path boundaries, and generated documents missing a baseline. A hash mismatch or missing baseline is reported as a warning because normal document editing is expected; malformed manifests, unsupported versions, path errors, mode conflicts, and missing listed files are errors. This is a baseline/overwrite check, not a tamper-proof signature. Standard/Full BLOCKED rows in strict mode require `reason: ...; next action: ...`; Lite Notes follow the same rule. Evidence records include `capture_complete`, `tree_cleanup`, `publication_status`, and (on failed publication) a machine-readable summary; a preserved `.harness-evidence-*.tmp` is recovery material, not a successful published evidence file. Ordinary project files without marker/mode/manifest are treated as ambiguous and never silently initialized.

## Strict BLOCKED checks

Only `--strict` adds the following blocker checks, consistently across Lite Notes and Standard/Full blocker cells:

- Missing or empty reason/action fields: `BLOCKED_WITHOUT_ACTION` (empty blocker records retain `BLOCKED_WITHOUT_REASON`).
- Clearly placeholder-only actions such as `wait`, `pending`, `TBD`, `等待`, or `待定`: `BLOCKED_ACTION_UNCLEAR`. Case, simple Markdown wrappers, and trailing punctuation do not hide placeholders.
- Fields may be separated by semicolons or newlines. English `reason:` / `next action:` and Chinese `原因：` / `下一步：` are supported. Short actions are not rejected solely for their length.

Examples:

```text
reason: API unavailable; next action: API owner restores endpoint and reruns contract test
原因：接口格式未确认；下一步：产品负责人确认响应字段
```

This is a small, deterministic formatting/placeholder check, not natural-language understanding. Passing it does not prove that an owner, dependency, or action is correct. More detailed project policies still require review. Non-strict behavior is unchanged.

## Workflow

Clarify high-impact decisions, record assumptions with revisit conditions, execute one vertical slice, verify from current evidence, update only the selected mode's artifacts, and stop at the task boundary. `TASK_STATUS.md` is the task-state source of truth; `PROJECT_STATE.md` is navigation; checkpoints are history; evidence records execution facts. Read direct dependencies progressively. Do not let multiple agents concurrently overwrite authoritative state files.

## Health review

See [HEALTH_REVIEW.md](HEALTH_REVIEW.md) for the complete review scope, corrected defects, verification commands, and residual risks. A passing local gate is not proof of product acceptance, adversarial filesystem safety, or successful loading in a host application.

## References

Read only what the mode needs: `references/questioning.md`, `artifact-contracts.md`, `task-and-checkpoint.md`, `verification-and-release.md`, `prompt-templates.md`, and `modes.md`.
