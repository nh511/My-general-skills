# Artifact ownership

- `TASK_STATUS.md`: authoritative current task state.
- `DEVELOPMENT_PLAN.md`: planned phases and contracts, not live status.
- `PROJECT_STATE.md`: compact navigation snapshot, never proof of live Git or tests.
- `DECISIONS.md`: durable choices and rationale.
- `docs/contracts/`: public interfaces, schemas, ownership, invariants, compatibility.
- `docs/sessions/`: dated handoff history, attempts, remaining acceptance, next action.
- `docs/evidence/`: concise verification facts and limitations.
- `ENVIRONMENT_HANDOFF.md`: reproducible setup; never credentials.

When documents conflict, prefer current code/tests/live command output, then task acceptance/contracts, then status summaries, then historical checkpoints, then chat. Generated summaries must not override live evidence.
