# Complete Code Health Review

## Scope

Reviewed all five runtime Python modules, all eight test modules, seven reference documents, SKILL.md, agent metadata, GitHub Actions, Git ignore rules, README, and changelog. This is a code review plus local verification, not a guarantee of defect absence or a security certification.

## Corrected Defects

- Initializer and validator previously enforced different manifest schemas. A shared `harness_manifest.py` now defines schema version, supported modes, canonical paths, and SHA-256 entry shape before initialization writes anything.
- Malformed manifest mode values such as lists could cause a TypeError; they now fail clearly without writes or traceback.
- Task-table parsing removed all trailing pipe characters and could lose empty final columns. Only a single table border is now removed.
- Standard/Full JSON evidence suffix checks were case-sensitive while Lite was not. They now agree.
- Checkpoint matching could accept T-10 for T-1 and could incorrectly require the text `none` in history. Token boundaries and inactive-task handling are now explicit.
- Empty multiline BLOCKED fields could consume the following label. Parsing now permits horizontal whitespace after colons, not arbitrary newlines.
- A failed deletion of the temporary evidence name after successful hardlink publication was incorrectly reported as publication failure. It is now a cleanup warning.
- Pipe-read errors now contribute to capture warnings. Git source identity uses tolerant UTF-8 decoding.
- Initialization and validation have explicit filesystem-error boundaries; partial initialization is reported, not represented as success.

## Maintainability

- Removed duplicated manifest path parsing and redundant initializer JSON validation.
- Added focused regression tests for the defects above.
- Fixed import order and unused imports/variables. Basic Ruff rules are local to this project and target Python 3.10.
- CI runs the same basic static checks in addition to compilation and regression tests. Runtime dependencies remain standard-library only.
- Tests have per-command timeouts and force UTF-8/no-bytecode subprocess environments.
- Restored explicit links to the supporting references in SKILL.md.

## Local Verification

Python 3.12 on Windows:

```text
python -B -m unittest discover -s project-harness/tests
Ran 78 tests in 42.271s
OK

python -m ruff check --no-cache project-harness
All checks passed!
```

Syntax checks and Black formatting checks are also run locally. Ruff 0.17.6 and Black are development tools, not runtime requirements. Mocked cleanup/permission failures deliberately print warnings during the suite; those are asserted failure-path exercises, not unexpected operational failures.

Positive-flow coverage includes Lite, Standard, and Full initialization, real command execution, generated JSON evidence, task-state updates, checkpoint handoff, and strict validation. A Unicode project directory with spaces is exercised. Large output tests verify fixed-size buffers and concurrent stdout/stderr handling; they are not a process peak-RSS benchmark.

## Remaining Risks And Limits

- No actual GitHub Actions run or live Codex loading/UI validation was performed. Only local Windows Python 3.12 execution is claimed, not every configured CI matrix combination.
- The runner is not a sandbox. Commands may change arbitrary files within their own permissions. Path checks do not defend against an adversary concurrently replacing junctions/symlinks.
- Process-tree cleanup remains best effort; detached descendants, process-ID reuse, permissions, or slow console destinations can defeat complete cleanup/capture.
- Secret scanning is heuristic. Fragment boundaries can lose context; console output is intentionally not redacted. Review evidence before sharing or committing it.
- Evidence is editable JSON, not signed proof or product acceptance. Strict metadata verifies shape and time ordering, not truth, freshness, test quality, or target-environment acceptance.
- Hardlink publication requires filesystem support. Unsupported filesystems fail closed and retain staging material. Multi-file initialization is not transactional and mode migration is manual.
- Markdown handling supports the documented simple heading/table/link format, not a complete CommonMark parser. Complex link titles, nested parentheses, code fences, or unusual escaping may need manual review.
- Hash drift is expected after project documents are edited. It warns and prevents template overwrite; it does not invalidate real project work or require rebasing the original generation baseline.
- Legacy Lite documents without a Task ID retain weaker evidence-to-task binding. Add a Task ID during explicit migration.
- Upstream licensing was not verified; review redistribution rights before public distribution.

## Assessment

The local gates are green and the documented core workflows are exercised. The code is suitable for controlled project use or a release candidate. Formal stable-release claims should wait for real CI matrix and host-loading checks. Further changes should be driven by observed defects, not repeated expansion of speculative rules.
