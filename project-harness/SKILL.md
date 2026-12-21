---
name: project-harness
description: Execute and verify project tasks, preserve concise repository memory, and resume work across sessions. Use for tracked development, handoffs, or explicit project setup.
metadata:
  short-description: Resume project work and verify changes with minimal overhead
---

# Project Harness

Follow the user's requested outcome. For advice or review, answer directly. For implementation, inspect the target, preserve user changes, act and verify. Keep internal planning, mode selection and checklists out of the conversation.

## When to ask

Use the request, prior decisions, code and tests first. Make reversible implementation choices using project conventions. Ask only when an unresolved choice materially changes the outcome and lacks a safe default, an action needs missing authorization, or the user requested a review gate. Group known blockers into one short question with a recommendation. Continue independent work. After an answer, proceed without reconfirming it.

## Ordinary work

A small fix can stay small in a Full project. Check the affected paths and local rules, make the requested changes, run focused checks and any required gates, then briefly report the result and relevant limits. Complete all requested steps without stopping between them. Increase verification as risk rises. Never overwrite unrelated work, expose secrets, force-push or publish without authorization.

For release or high-risk work see [verification](references/verification-and-release.md). Skip scaffolding for routine work. Consult project memory only for tracking, setup, handoff or missing context.

## Project memory

- On resume, use the requested task ID or the active pointer in `PROJECT_STATE.md`. Look up just that row in `TASK_STATUS.md` (Lite uses `TASK.md`). Follow only relevant links. Check live code and working state before relying on history.
- Update existing records when progress changes what the next session needs. Preserve attempts and blockers. Tracked `DONE` requires matching successful JSON evidence and satisfied acceptance. See [handoff](references/task-and-checkpoint.md) for checkpoints and evidence.
- For explicit setup or durable tracking, see [layouts](references/modes.md). Changing task scope or risk never automatically migrates files. For unclear project goals see [clarification](references/questioning.md).
