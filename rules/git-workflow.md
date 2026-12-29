# Git workflow

- Follow the repository's branching and commit conventions. Work on a feature branch when the project uses them.
- Check `git status` before starting and leave unrelated user changes untouched.
- Commit in small, coherent steps when the user or repository expects commits.
- Pushing, opening pull requests and merging follow the user's and harness's instructions.

## Parallel work

- Only tasks in the same execution wave may run together.
- Give each concurrent writing task its own worktree when the harness supports it. Otherwise run them in the shared checkout only if their owned paths are disjoint; if in doubt, run sequentially.
- A worktree must start from the commit that contains all upstream work. Commit or otherwise share `project-context/` first, because uncommitted files are absent from a new worktree.
- Shared files such as lockfiles, manifests and route registries belong to one task at a time.
- The orchestrator integrates results one at a time, resolves conflicts against the contracts, and reruns checks.

## Needs approval

Force pushes, history rewrites, deleting branches or worktrees that hold unmerged work, and discarding user changes are `destructive`.
