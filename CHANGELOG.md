# Fusion revision notes

## Retained

Concise workflow references, progressive reading, focused questioning, risk-sized evidence, explicit exits, and multi-agent path ownership. Implicit invocation remains disabled.

## Integrated and corrected

- Adopted the local skill-codex validator and evidence runner as a base; skill-codex was not modified.
- Implemented real Lite/Standard/Full/Auto initialization and project/risk metadata.
- Forced replacement always makes a microsecond timestamped backup. Removed redundant `--backup`; existing templates must carry a generated marker. A marker does NOT prove a file is unmodified: inspect the dry run and retain backups.
- Validate all planned targets and backup paths before writing. This is local filesystem protection, not protection against an adversary changing links concurrently.
- Added `UNINITIALIZED_PROJECT`, active-task compatibility, invalid-UTF-8 errors, replacement-character checks, JSON evidence object checks, and Lite failed-evidence checks.
- Added preflight using an explicitly heuristic `likely_project_type`.
- Added optional user-supplied `--failure-class` for nonzero command exits; timeout and external blockers remain separately recorded.

## Hardening revision

- Mode changes between any tiers now stop, including Standard/Full and --force; high-risk conflicts stop as well.
- Manifest SHA-256 baselines protect manually edited generated files; untracked legacy templates are protected.
- Individual template/manifest writes use same-directory staging and atomic replacement; the entire multi-file operation is not transactional.
- Evidence rejects bool/float exit codes; strict mode requires execution metadata and ordered timezone-aware timestamps.
- Checkpoints use safe UTF-8 reading even without an active task. New Lite templates include Task ID and compare evidence identity.
- Verification capture uses fixed-size reads and byte head/tail buffers with separate live streams; startup failures, timeout results, and short-output nonduplication have regression coverage.
- Local Windows syntax checks and 39 tests passed. Added large concurrent stdout/stderr and 80MB buffer-feed tests; these are not a process RSS benchmark or a complete cross-platform tree-kill audit.

## Focused refinement

- Confirmed that the existing legacy Full fallback was reachable; added a regression test rather than rewriting it.
- New Lite templates separate Evidence/Notes; legacy Notes JSON links remain compatible when no Evidence section exists.
- Mixed task records now produce an explicit conflict. Short output tail is empty, avoiding duplicate interpretation.
- Evidence publication uses a flushed staging file plus exclusive hardlink, preventing partial final JSON and same-name clobbering. Unsupported filesystems fail closed with a staging path for recovery.
- Obvious token-shaped command arguments are rejected before execution. Test subprocess decoding now tolerates localized Windows errors.
- Local regression suite: 44 tests passed. GitHub CI remains unexecuted here.

## Identification and status revision

- Corrected initialization mode detection: manifest mode has priority; ordinary task filenames without a confirmed mode are ambiguous rather than Standard.
- Added direct regressions for ordinary TASK_STATUS.md plus AGENTS.md and for a lone ordinary task index.
- Strict/Full manifest checks report malformed data, missing files, mode conflicts, and overwrite-protection baseline drift. Hash changes are warnings, because task documents are expected to be edited; this is not a signature or tamper detector.
- Strict BLOCKED records need both `reason:` and `next action:` in Lite Notes or the Standard/Full blocker cell.
- Evidence includes capture completeness and cleanup status; failed publication emits a structured summary distinguishing command outcome from publication failure. Temporary evidence is excluded from this repository's Git status, without deleting recovery material.
- Local complete regression suite: 52 tests passed. GitHub CI and live Codex loading remain unverified.

## Manifest validation revision

- Strict/Full validation now checks schema version 1, supported mode, canonical POSIX project-relative paths, 64-hex SHA-256 values, listed files, path boundaries, and untracked generated management documents.
- Hash drift remains a warning because managed task documents are expected to change; malformed structure, unsupported versions, path errors, mode conflicts, and missing listed files are errors.
- Added cross-platform path, version, hash-format, untracked-file, and ordinary-file ambiguity tests. Local regression suite now has 59 tests.


## Strict BLOCKED revision

- Added shared English/Chinese reason/action field parsing for Lite, Standard, and Full.
- Strict validation rejects clearly placeholder-only actions using `BLOCKED_ACTION_UNCLEAR`; missing fields retain `BLOCKED_WITHOUT_ACTION`. Normal validation is unchanged.
- Avoided blanket bans on short actions or specific waits; the rule is a deterministic placeholder check, not semantic acceptance.
- Added mode parity, strict toggle, empty field, punctuation, Chinese, multiline, and concrete-action regressions. Local full suite: 66 tests passed.

## Complete health review

- Reread every source, test, reference, configuration, README, and changelog file.
- Shared manifest schema/path helper now protects initialization as well as validation; malformed mode types and unsupported baselines fail before writes.
- Preserved trailing empty task-table columns; standardized JSON suffix handling; fixed checkpoint task token boundaries and `none` navigation behavior.
- Validator and initializer report filesystem errors without CLI tracebacks; BLOCKED field parsing no longer consumes a following line after an empty field.
- Evidence already published is not mislabeled failed when temporary-name cleanup fails. Pipe read failures are recorded, and Git identity decoding is UTF-8 tolerant.
- Added basic pinned Ruff checks to CI and project-local rules. Tests use bounded command timeouts and avoid bytecode pollution.
- Complete local gate: 78 tests passed, syntax checks passed, Ruff passed. Added Unicode-path and Standard/Full successful task/evidence/checkpoint end-to-end cases.

## Limits

Evidence JSON can be edited and is not a signed audit trail. Exit code zero does not prove acceptance. Evidence JSON is intended to be versioned only after review. Legacy Lite files without Task ID retain weaker identity checking. Secret scanning/classification are heuristic; truncated fragments may omit secret context. Tree cleanup is best effort. No live Codex installation or GitHub CI execution was performed here. Multi-file initialization is not transactional and manual migration remains required.

## Attribution/provenance

Original concept: https://github.com/nh511/My-general-skills . This local revision includes code from the user's skill-codex directory and a reconstructed earlier skill-deepseek version. No license was verified from upstream; review upstream licensing before redistribution. No upstream clone, commit, push, or installation is claimed.
