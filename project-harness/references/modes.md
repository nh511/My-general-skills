# Modes and risk policy

## Lite

Use for a bounded low-risk change. Do not create the full memory layer. Report:

- goal and non-goal;
- files/scope changed;
- minimal acceptance;
- verification command/result;
- remaining limitation.

## Standard

Use for a feature, bug fix, or change spanning multiple files. Maintain a task row and project state. Create a checkpoint only when work crosses sessions or has a blocker.

## Full

Use for multi-phase, public API, persistence, security/privacy, release, migration, multi-agent, or high-cost work. Use contracts, evidence, environment handoff, phase gates, and explicit user decisions.

## Risk classification

- **low**: reversible, local, no public behavior or data changes;
- **medium**: multiple modules, user-visible behavior, or dependency changes;
- **high**: security, privacy, public API, persistence, migration, release, cost, or irreversible behavior.

If risk rises, pause and propose moving to a higher mode. Do not silently create a large documentation layer for a low-risk task.

## Exit conditions

- Lite ends after the minimal meaningful verification and concise report.
- Standard ends after task acceptance, required tests, state update, and (if needed) checkpoint.
- Full ends at the phase/task boundary with evidence and the next authorized action.
- A maintenance project may freeze its plan; no cross-session need means no mandatory environment handoff.
