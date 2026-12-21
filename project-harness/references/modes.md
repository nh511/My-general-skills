# Choosing a repository layout

Layout controls persistent files. Task risk controls checks. The user's request and applicable permissions determine what may be done. Keep these decisions independent.

Reuse the existing layout. An untracked local fix needs no new files for tracking, even in a large repository. If a user requests continuity and an existing issue or note suffices, update it. If a repository needs new tracking, choose the smallest layout consistent with that request.

- Lite tracks a single task in `TASK.md`.
- Standard tracks multiple tasks across sessions with `PROJECT_BRIEF.md`, `TASK_STATUS.md`, `PROJECT_STATE.md` and `DECISIONS.md`.
- Full adds project rules, plans, contracts, release evidence and environment handoff for coordinated work.

For setup only, use `scripts/init_harness.py ROOT --mode lite|standard|full --dry-run` with one selected mode, then omit `--dry-run` to create missing files. Inspect collisions. Avoid `--mode auto` heuristics for individual tasks. Preserve the manifest. Never use `--force` to migrate. Resolve competing task records before writing them. Continue independent work if setup is blocked.

Fill known facts from the request and repository. Review generated placeholders yourself, keep unresolved product decisions visible, and avoid inventing confirmation. For ownership see [artifact contracts](artifact-contracts.md). For user examples see [prompts](prompt-templates.md).

Use `scripts/preflight.py ROOT --json` for uncertain project boundaries or toolchains. Check that the Git root belongs to the project. Scope inspection to the target if the Git root is a broad parent. Outside Git, use filesystem facts only.
