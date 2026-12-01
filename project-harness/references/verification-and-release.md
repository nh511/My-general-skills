# Verification, failure, integration, and release policy

## Verification ladder

Use the cheapest meaningful check first, then the required gates:

1. Formatting, syntax, reference, and static checks.
2. Focused unit or contract tests.
3. Direct consumer/integration tests.
4. Required build configurations and target environment.
5. Phase gate with related tasks.
6. Final product acceptance through real user flows and supported environments.

Run Debug/Release or equivalent configurations when the project's acceptance requires them. Do not rerun expensive checks without a relevant code, configuration, environment, or acceptance change.

## Evidence

For each meaningful gate record:

- source commit or clean-copy identity;
- tool and dependency versions;
- command and working directory;
- exit code;
- result count and first relevant failure;
- whether the run used a fresh or reused build/cache;
- evidence path;
- remaining limitations.

Separate these facts:

- implemented;
- locally verified;
- committed;
- pushed;
- verified from a clean checkout;
- accepted in the target environment.

## Retry and blocker handling

The project may override the default. Otherwise:

- preserve the first failure;
- find the root cause rather than weakening assertions;
- allow at most three repair attempts for the same task failure;
- count attempts across sessions;
- after the limit, stop dependent work and report the exact blocker and external action;
- do not reset the counter by opening a new conversation.

A network, permission, missing tool, or unavailable target environment is an external blocker, not proof that business code is wrong. Record it separately and do not falsely mark the task done.

## Integration and publishing

Before commit:

- inspect `git diff --check`;
- review staged paths and generated-file exclusions;
- preserve unrelated/user modifications;
- run the task's required tests;
- scan for secrets when publishing policy requires it.

After an authorized task commit:

- fetch/integrate upstream safely;
- push without force unless explicitly authorized;
- verify the live remote ref;
- record the published commit and any remote limitations.

Do not publish merely because a checkpoint exists. Do not treat a successful push as acceptance.
