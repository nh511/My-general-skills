# Artifact ownership and minimum schemas

## Source-of-truth hierarchy

Use the strongest available evidence in this order:

1. Current code, schema, and automated tests.
2. Current task acceptance and contract documents.
3. Live command output and target-environment evidence.
4. `TASK_STATUS.md` and `PROJECT_STATE.md` as navigation/status summaries.
5. Checkpoints and historical evidence as dated handoff records.
6. Chat history as a convenience, never as the only project state.

A contradiction must be reported and resolved; do not silently choose the most convenient document.

## Artifact responsibilities

| Artifact | Owns | Must not become |
|---|---|---|
| `AGENTS.md` | Stable rules and boundaries | A project diary or full architecture manual |
| `PROJECT_BRIEF.md` | Purpose, users, MVP, non-goals, success | A task log |
| `DEVELOPMENT_PLAN.md` | Phases, dependencies, task contracts, gates | A live test log |
| `TASK_STATUS.md` | One authoritative row per task and acceptance state | A duplicate of every log line |
| `PROJECT_STATE.md` | Compact current phase, active slice, blocker, resume pointer | Proof that a test just ran |
| `DECISIONS.md` | Durable choices and rationale | Temporary debugging notes |
| `docs/contracts/` | Interfaces, schemas, ownership, invariants, compatibility | Unreviewed speculation |
| `docs/sessions/` | Dated task handoff, attempts, next step | The permanent API specification |
| `docs/evidence/` | Concise commands, versions, exit codes, result summaries | Secrets or unbounded raw output |
| `ENVIRONMENT_HANDOFF.md` | Reproducible machine/tool setup and limitations | User credentials or generated caches |

## Minimum task row

Every task should identify:

- ID and concise name;
- status (`TODO`, `IN_PROGRESS`, `REVIEW`, `DONE`, `BLOCKED` or project equivalent);
- goal and non-goal;
- dependencies and direct consumers;
- deliverables and files/modules likely involved;
- acceptance conditions;
- verification commands/environment;
- evidence link;
- remaining acceptance or blocker.

## Minimum project state

Keep it short:

- updated date;
- task status counts;
- current phase;
- active task or `none`;
- active checkpoint path;
- verified blockers and external actions;
- next authorized decision/task;
- links to the task table and acceptance plan.

Never store an unqualified "latest commit", "clean workspace", or "remote synced" claim. Use a dated baseline and require a fresh Git check.
