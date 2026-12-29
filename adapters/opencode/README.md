# OpenCode

```bash
python3 scripts/install.py install --harness opencode --target /path/to/project
python3 scripts/install.py install --harness opencode --scope user
```

Installs `.opencode/skills/ai-engineering-team/` and `.opencode/agents/aet-*.md` (under `~/.config/opencode/` for user scope). In V2, mention `@ai-engineering-team` to load it.

The generated agents use only `description` and `mode: subagent`, which both V1 and V2 accept.

## Delegation

V2 uses the `subagent` tool; V1 uses the Task tool. In V2 subagents always run in the background: the call returns a `sessionID` and the report arrives later. Use that id as `--invocation` and wait for every report in the wave.

Optional V2 restriction so a specialist cannot launch subagents, in `opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "agents": {
    "aet-qa-engineer": {
      "permissions": [{ "action": "subagent", "resource": "*", "effect": "deny" }]
    }
  }
}
```

## Limitations

- In V2 a non-empty agent body replaces the provider's base prompt.
- V2's default nesting depth is one.
- No per-subagent worktree option is documented. Keep concurrent writes disjoint or run sequentially.
- Do not mix V1 fields (`permission`, `tools`, `temperature`) with V2 fields in one file.
