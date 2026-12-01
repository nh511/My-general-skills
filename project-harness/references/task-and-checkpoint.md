# Vertical slice and checkpoint template

## Vertical-slice definition

A task is a good slice when it has:

- one observable outcome;
- a bounded implementation surface;
- explicit upstream and downstream contracts;
- independent verification;
- a safe stopping point.

It may cross layers when that is necessary for a coherent user-visible result. Do not split a provider and its required caller into separately broken commits merely to make task counts look smaller.

## Session-start reading order

1. Live Git status and current commit.
2. `PROJECT_STATE.md` and the active checkpoint, if any.
3. The selected `TASK_STATUS.md` row.
4. The selected acceptance section.
5. Direct upstream/downstream contracts.
6. About 3–5 relevant source/test files, then concrete dependencies only as needed.

## Checkpoint template

```markdown
# <date> <task-id> checkpoint

- Goal:
- Status:
- Branch and verified commit baseline:
- Working-tree/user changes:
- Scope completed:
- Scope intentionally not started:
- Contracts consumed:
- Contracts produced or changed:
- Verification commands and exit codes:
- Test/build/environment versions:
- Evidence paths:
- Failures and repair attempts:
- Remaining acceptance:
- Blocker and required external action:
- Next exact action:
- Minimum files the next session should read:
```

A finished task still needs a concise checkpoint when another session will depend on its contracts or evidence. For a trivial documentation-only change, a focused state update may be enough.

## Handoff quality check

The next session must be able to answer from the repository:

- what was actually completed;
- what was only designed or partially verified;
- which commit/evidence is relevant;
- what user changes must be preserved;
- how many retries have occurred;
- what exact command or decision comes next.
