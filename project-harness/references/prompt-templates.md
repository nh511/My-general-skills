# Prompt templates

## Lite

Use project-harness in lite mode. Goal: <small change>. Do not initialize the full memory layer. Implement only this change, run the smallest meaningful check, report scope and result, then stop.

## Standard task

Use project-harness in standard mode. Project: <path>. Task: <id/name>. Check live Git and user changes, read the task acceptance and direct dependencies, implement and verify only this slice, update state/checkpoint if needed, then stop.

## Full bootstrap

Use project-harness in full bootstrap mode. Project: <path>. Clarify purpose, MVP, non-goals, constraints, and acceptance before business implementation. Confirm the plan, then create only necessary artifacts.

## Handoff/review

Use project-harness to review or resume <task>. Recheck Git, environment, dependencies, and evidence. Distinguish verified facts from history and report the next authorized action. Do not reset attempt counts or broaden scope.
