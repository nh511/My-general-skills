---
name: project-harness
description: Initialize or continue a repository-centered software project workflow with requirements clarification, task decomposition, contracts, low-context session handoffs, verification evidence, and controlled release steps.
metadata:
  short-description: Plan, execute, and hand off project work safely
---

# Project Harness

Use this skill when the user wants to start a project systematically, establish a repository memory layer, split work into verifiable tasks, continue work across sessions, or perform a staged acceptance/release workflow.

This skill governs **how work is organized**. It does not replace project-specific requirements, architecture, tests, or user authorization.

## Route the request

Choose one mode before changing files:

- **Bootstrap**: the repository has no trustworthy project harness, or the user asks to analyze and plan a new project. Read [questioning.md](references/questioning.md), then [artifact-contracts.md](references/artifact-contracts.md).
- **Continue one task**: the repository already has the harness and the user names a task or clear goal. Read `AGENTS.md`, `PROJECT_STATE.md`, the relevant `TASK_STATUS.md` row, the acceptance contract, the active checkpoint, and only direct upstream/downstream contracts. Read [task-and-checkpoint.md](references/task-and-checkpoint.md).
- **Handoff or review**: the user asks to switch machines, review status, or prepare a release. Read the relevant checkpoint and [verification-and-release.md](references/verification-and-release.md); do not infer current Git or environment state from old documents.

If the mode is ambiguous, inspect only the repository root and state filenames first. Ask a focused question when the ambiguity changes scope or authorization.

## Non-negotiable workflow rules

1. **Clarify before committing to high-impact decisions.** Ask targeted questions about purpose, users, MVP, non-goals, platforms, constraints, risks, acceptance, and external dependencies. Do not endlessly interrogate the user: record reversible assumptions and isolate unknowns as small investigation tasks.
2. **Do not implement an unclear product decision.** If an unresolved choice changes product behavior, data safety, cost, public API, persistence, or architecture, pause for confirmation. Low-risk reversible details may use a documented assumption.
3. **Use one coherent, verifiable vertical slice per session by default.** A session may include its implementation, debugging, tests, evidence, status update, and commit for that same slice. Starting a separate session for an independent goal is recommended, not an absolute rule.
4. **Connect work with durable contracts, not chat history.** Put API/schema/ownership/invariant decisions in code, tests, and `docs/contracts/` or the project's equivalent. A checkpoint records where work stopped and how to resume; it is not the permanent home of a public contract.
5. **Read progressively.** Check live Git first, locate symbols with search, read a small set of relevant files, then follow concrete dependencies. Do not dump the whole repository, all historical logs, generated output, or baseline data into context.
6. **Verify claims against current evidence.** Code, tests, live commands, and current Git are stronger evidence than a stale state card. Distinguish implemented, locally verified, committed, pushed, and externally accepted.
7. **Do not claim DONE from partial work.** If only part of the acceptance is complete, use the project's partial/review state. If an external dependency blocks the task, record the exact blocker and stop dependent work.
8. **Integrate continuously.** After a task, validate direct integration with its immediate consumers; after a phase, run the phase gate; reserve full product acceptance for the final user-flow and target-environment check.
9. **Protect user work and authorization.** Inspect existing modifications before editing. Do not overwrite user changes, alter global configuration, force-push, publish secrets, or make unrelated commits. Push only when the user or project policy authorizes it.
10. **Keep the memory layer short and maintained.** Update the state card when the active goal, blocker, or next step changes; update the task table when acceptance changes; update decisions/contracts when durable behavior changes; create a checkpoint at task boundaries or interruption. Mark historical facts as historical.

## Bootstrap sequence

When bootstrapping, do not start business implementation in the same step unless the user explicitly asks for it and the requirements are sufficiently clear:

1. Inspect the repository without traversing all source files.
2. Ask only the high-impact clarification questions still unanswered.
3. Summarize confirmed decisions, assumptions, open questions, non-goals, and risks for user confirmation.
4. Create or update the project memory layer and task plan.
5. Split the plan into tasks with inputs, outputs, dependencies, acceptance, verification, environment needs, and a clear boundary.
6. Identify the first recommended task and produce a short task-start prompt.

Use `scripts/init_harness.py` only to scaffold missing generic files; review and customize every generated document. It never authorizes implementation, commit, or push.

## Task sequence

For a named task:

1. Check `git status --short --branch`, current commit, and remote freshness when relevant.
2. Read the state card, the task row and acceptance contract, the active checkpoint, and direct contracts only.
3. Mark the task `IN_PROGRESS` if the repository uses that state.
4. Implement only the agreed vertical slice, including necessary tests and direct integration changes.
5. Run the smallest meaningful checks first, then required Debug/Release or target-environment gates. Do not loosen tolerances or rewrite expected results to hide a failure.
6. Diagnose failures by root cause. Preserve the first error, attempt count, fix, command, and exit code. Use the project policy's retry limit; the default is up to three repair attempts before stopping and reporting a blocker.
7. Record evidence and remaining acceptance, update task status/state, and write a checkpoint using [task-and-checkpoint.md](references/task-and-checkpoint.md).
8. Review diff scope, generated files, secrets, and user modifications. Commit/push only if authorized; verify the live remote after publishing.
9. Stop at the task boundary. Do not silently start the next task.

## Context and session handoff

A new session should recover from the repository, not from copied chat history:

- read the current state card and its active checkpoint;
- read the selected task and direct contracts;
- use the checkpoint's verified results, unresolved acceptance, failure count, and next action;
- re-check volatile facts such as Git, environment, remote branches, and installed tools.

A new session is not a way to reset failures or bypass a blocker. If the same work continues, preserve the existing task identity and attempt count.

## Default artifact navigation

Prefer these names when the project has no established equivalent:

- `AGENTS.md`: stable rules, architecture red lines, verification entry points, and document navigation.
- `PROJECT_BRIEF.md`: purpose, users, MVP, non-goals, constraints, and success measures.
- `DEVELOPMENT_PLAN.md`: phases, dependencies, task contracts, and integration gates.
- `TASK_STATUS.md`: the authoritative task table.
- `PROJECT_STATE.md`: compact current state and resume pointer; not proof of live Git.
- `DECISIONS.md`: durable decisions and rationale.
- `docs/contracts/`: public interfaces, schemas, ownership, invariants, and compatibility rules.
- `docs/sessions/`: task checkpoints and handoff records.
- `docs/evidence/`: concise verification summaries; keep bulky raw logs outside Git or under the project's generated-output policy.
- `ENVIRONMENT_HANDOFF.md`: machine/environment recovery. Use a technology-specific name only when it adds real value, such as `UE5_NEW_MACHINE_HANDOFF.md`.

Follow existing project conventions instead of renaming an established repository.

## Supporting references

Read only the reference needed for the current mode:

- [questioning.md](references/questioning.md): staged grilling-me questions and stop conditions.
- [artifact-contracts.md](references/artifact-contracts.md): memory-layer ownership and task-table fields.
- [task-and-checkpoint.md](references/task-and-checkpoint.md): vertical-slice and checkpoint templates.
- [verification-and-release.md](references/verification-and-release.md): evidence, retry, integration, and publishing gates.
- [prompt-templates.md](references/prompt-templates.md): concise prompts for bootstrap, task execution, handoff, and review.
