---
name: project-harness
description: Organize software work with proportionate requirements clarification, repository memory, verifiable tasks, safe handoffs, and evidence-based release. Choose lite, standard, or full mode before editing.
metadata:
  short-description: Plan, execute, and hand off project work safely
---

# Project Harness

Use this skill when a request involves project planning, a multi-step implementation, cross-session continuity, task handoff, review, or staged release. For a one-file or low-risk change, use **lite** mode and do not create the full memory layer.

## Select a mode

- **lite**: one small fix, documentation edit, command check, or bounded single-file change. When scaffolding, create only `TASK.md` with goal, non-goal, acceptance, verification, status, and evidence/limitations. For an ephemeral task the response or an existing task note may suffice; do not run scaffolding just to create paperwork.
- **standard**: a normal feature or bug fix that may span several files or sessions. Scaffold `PROJECT_BRIEF.md`, `TASK_STATUS.md`, `PROJECT_STATE.md`, and `DECISIONS.md`; add a focused checkpoint only when crossing sessions.
- **full**: a large, multi-phase, high-risk, multi-agent, or release-oriented project. Use the full artifact set, contracts, evidence, environment handoff, and phase gates.

If the user did not choose a mode, infer the smallest suitable mode. Ask before switching from lite to standard/full when that would create durable files or change scope.

## Preflight before editing

1. Inspect the target directory, live Git status, current branch/commit, and user changes when available.
2. Identify the project type, toolchain, and risk level. Do not assume the Skill repository is the managed project.
3. Preserve unrelated changes. If the workspace is not a Git repository, use filesystem mode and state that limitation.
4. In standard/full mode, read the current state, selected task, acceptance, checkpoint, and only direct contracts/dependencies.

## Modes and workflow

### Bootstrap

For a new or unstructured project: clarify purpose, users, MVP, non-goals, constraints, acceptance, and decision ownership. Classify unknowns as `confirm`, `assumption`, `investigation`, or `deferred`. Summarize decisions for confirmation before durable planning. Use `scripts/init_harness.py` only to scaffold missing files; scaffolding is not completed planning.

### Task execution

Work on one coherent, verifiable slice. Define goal, non-goal, dependencies, deliverables, acceptance, verification, environment needs, and direct consumers. Implement only that slice, run the cheapest meaningful checks first, then required integration/target gates. Stop at the task boundary.

### Handoff/review

Re-check volatile facts (Git, environment, dependencies, remote) instead of trusting old documents. Distinguish implemented, verified, committed, pushed, clean-checkout verified, and target-environment accepted. A new session never resets failure attempts or bypasses blockers.

## Source-of-truth rules

- Current code, schemas, tests, and live command output outrank documents.
- `TASK_STATUS.md` is the authoritative task-state index.
- `DEVELOPMENT_PLAN.md` is planning only; `PROJECT_STATE.md` is navigation only.
- Checkpoints are dated handoff history; evidence records verification facts.
- A generated summary must not override live evidence.

## Safety and completion

Do not overwrite user work, global configuration, secrets, or unrelated files. Do not force-push. Do not claim `DONE` without current acceptance evidence. Separate code/test failures from network, permission, environment, authorization, and product-decision blockers. Use a retry budget appropriate to the failure type; do not reset it by opening a new session.

## Artifact tiers

Full mode may use `AGENTS.md`, `PROJECT_BRIEF.md`, `DEVELOPMENT_PLAN.md`, `TASK_STATUS.md`, `PROJECT_STATE.md`, `DECISIONS.md`, `ENVIRONMENT_HANDOFF.md`, `docs/contracts/`, `docs/sessions/`, and `docs/evidence/`. Standard mode should create only what is needed. Lite mode should not scaffold these by default.

## Supporting references

Read only what the selected task needs:

- [modes.md](references/modes.md): size, risk, and stopping conditions.
- [questioning.md](references/questioning.md): clarification and assumptions.
- [artifact-contracts.md](references/artifact-contracts.md): artifact ownership.
- [task-and-checkpoint.md](references/task-and-checkpoint.md): task handoff and path ownership.
- [verification-and-release.md](references/verification-and-release.md): evidence and publication rules.
- [prompt-templates.md](references/prompt-templates.md): task-start prompts.
- [adapters.md](references/adapters.md): optional project-specific checks.

## Helper scripts

- `scripts/preflight.py <root> [--json]`: inspect Git/filesystem/protected mode, dirty paths, likely project type, tools, worktrees, and submodules without editing.
- `scripts/init_harness.py <root> [--mode auto|lite|standard|full] [--project-type TYPE] [--risk-level low|medium|high]`: create right-sized templates. `--dry-run` previews; `--force` only overwrites marked files whose manifest hash still matches, always backs them up, and never migrates modes. Lite includes a Task ID.
- `scripts/validate_harness.py <root> [--json] [--strict]`: validate mode-specific files, task rows, status counts, placeholders, links, evidence/blocker requirements, checkpoints, possible secrets, strict evidence field types, and evidence consistency.
- `scripts/run_verification.py --task ID --project-root ROOT [--risk-level LEVEL] [--failure-class CLASS] [--capture-output] -- COMMAND ...`: execute an explicit command. Default output is live and not stored; capture mode uses bounded head/tail buffers, preserves stdout/stderr, redacts saved fragments, and records timeout/start failures.

## Project type profiles

Use a small profile rather than forcing software-test assumptions: `software`, `data`, `infra`, `docs`, or `prototype`. Add technology-specific checks only when needed. The preflight result is a heuristic (`likely_project_type`), not an authoritative classification.

## Completion and handoff

At task end, update only selected-mode artifacts, record remaining acceptance and blocker class, review diff scope and secrets, and write a checkpoint when another session depends on the work. A new session re-checks volatile Git, environment, tools, remote state, and target assumptions. Use the smallest evidence detail appropriate to risk.
