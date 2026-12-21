# Verification and release

For platform-specific checks, consult [adapters](adapters.md) only as needed.

Use the cheapest meaningful check first: syntax/static, focused tests, direct integration, required build/target environment, phase gate, then final user flow. Match evidence detail to risk: low risk needs command/result; medium adds versions and limitations; high risk adds clean-checkout identity, environment, dependency and rollback/publish facts.

Separate implemented, locally verified, committed, pushed, clean-checkout verified, and target-environment accepted. A successful push is not acceptance.

Classify failures as code/test, flaky, network, permission, environment, authorization, or product-decision blocker. Count repair attempts only for relevant code/test failures; do not reset attempts with a new session. Stop dependent work when a blocker requires external action. Never weaken assertions or publish without authorization.

Before commit, inspect diff and generated files, preserve user changes, run required checks, and scan secrets where policy requires. Push only when authorized and never force-push.
