# Resuming and saving work

Use the current task row for status and acceptance. When an ID is supplied, search for that exact ID first. Otherwise use the active task pointer. If several tasks are plausible and repository evidence cannot distinguish them, ask which to resume. Read a linked checkpoint only for missing context about that task. Avoid loading previous sessions, entire backlogs, logs or plans by default.

Check live changes, relevant tests and any volatile facts needed for the next action. Recheck remote or target state only when the action depends on it. A checkpoint can explain a failed attempt. It cannot prove today's tests pass.

## Save the difference

Update at a meaningful milestone, blocker or handoff so an interrupted session can resume. Keep one current task record. Keep `PROJECT_STATE.md` short with active ID, checkpoint path, next action and relevant blockers. Preserve existing counts accurately if present. Add a decision only if its rationale affects future work. Coordinate writers to avoid clobbering another task's state.

For Lite, use the existing task notes. For Standard, write a dated checkpoint if the row and pointer cannot carry the handoff. For Full, maintain a valid checkpoint for handoff and whenever any row is in REVIEW, DONE or BLOCKED. Link it from project state and include the active task ID when set.

Keep checkpoints short. Record the ID, completed change, remaining acceptance, next concrete action and entry paths. Include relevant baseline or user changes, evidence links, failed attempts by category and outstanding decisions where applicable. Link long output. Preserve previous attempts when rolling forward. For BLOCKED give both `Reason:` and `Next action:` with a concrete external step.

## Tracked verification

For a tracked completion, use `scripts/run_verification.py --task ID --project-root ROOT --risk-level low|medium|high -- COMMAND ...` with the appropriate risk value. Link the resulting successful JSON record for that ID in the evidence field. Check all acceptance conditions before marking DONE. Use `scripts/validate_harness.py ROOT --strict --json` to check record consistency. Report any outstanding gaps separately from the code result. See [artifact ownership](artifact-contracts.md) when sources disagree.
