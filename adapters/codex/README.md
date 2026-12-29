# Codex

```bash
python3 scripts/install.py install --harness codex --target /path/to/project
python3 scripts/install.py install --harness codex --scope user
```

Installs `.agents/skills/ai-engineering-team/` and `.codex/agents/aet-*.toml`. Invoke with `$ai-engineering-team`.

## Delegation

Codex delegates when the user or a skill asks for it. Spawn the custom agent named in the assignment and wait for all agents in the wave. `/subagents` shows threads in the CLI.

Optional, in `.codex/config.toml`:

```toml
[agents]
max_concurrent_threads_per_session = 4
```

To restore skill descriptions in the initial list on Codex CLI 0.176+, add to `~/.codex/config.toml`:

```toml
[features]
omit_skill_descriptions = false
```

You can also add a line to `AGENTS.md`: "For multi-step engineering work, use the $ai-engineering-team skill."

## Limitations

- From CLI 0.176.0 the initial skill list omits descriptions by default, so explicit invocation is more reliable.
- Custom agents inherit the parent's sandbox and approvals. Read-only behavior is an instruction only.
- The subagent documentation describes no per-agent worktree option. Prefer parallel runs for read-only tasks, and keep concurrent writes strictly disjoint or sequential.
- In non-interactive runs, an action needing fresh approval fails.
