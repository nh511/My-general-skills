# Prompt templates

These are short wrappers around the skill. Replace placeholders; do not paste the whole project history.

## Bootstrap

```text
Use $project-harness in bootstrap mode.

Project root: <path>
User goal: <one paragraph>

First inspect only the root and existing project docs. Ask targeted high-impact questions before implementation. Do not write business code, commit, or push yet.
After confirmation, create/update the repository memory layer, task plan, contracts index, and first-task recommendation. State assumptions, non-goals, risks, and unresolved investigations.
```

## One task

```text
Use $project-harness in task mode.

Project root: <path>
Only task: <ID> <name>

Check live Git first. Read the state card, active checkpoint, selected acceptance row, and direct contracts. Implement and verify only this vertical slice. Preserve user changes, count failures across sessions, update evidence/status/checkpoint, and stop at the task boundary. Commit or push only if already authorized.
```

## Handoff or new machine

```text
Use $project-harness in handoff mode.

Project root: <path>
Revalidate the live Git, toolchain, dependencies, and clean-checkout assumptions. Read the current state card and active checkpoint. Do not infer success from old paths or cached commit claims. Report what is verified, what is only historical, and the exact next action.
```

## Review

```text
Use $project-harness in review mode.

Project root: <path>
Review <task/phase> against its acceptance contract and current evidence. Do not modify code unless explicitly asked. Identify contradictions, stale status, missing evidence, scope creep, and the smallest corrective action.
```
