# Task and checkpoint

A good slice has one observable outcome, bounded scope, explicit consumers/contracts, independent verification, and a safe stopping point. Read live Git first, then the state, task, acceptance, checkpoint, and direct dependencies.

For standard/full work crossing sessions, create a checkpoint with:

- goal, mode, status, branch and commit baseline;
- user changes and scope completed/not started;
- contracts consumed/changed;
- verification commands, exit codes, versions, and evidence paths;
- failures by category and repair attempts;
- remaining acceptance, blocker/external action, next exact action;
- minimum files for the next session to read.

Do not let multiple agents concurrently overwrite the same state file. Assign task/path ownership or use separate worktrees; integrate and revalidate before changing the authoritative state.
