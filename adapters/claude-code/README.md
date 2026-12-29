# Claude Code

```bash
python3 scripts/install.py install --harness claude-code --target /path/to/project
python3 scripts/install.py install --harness claude-code --scope user
```

Installs `.claude/skills/ai-engineering-team/` and `.claude/agents/aet-*.md`. Invoke with `/ai-engineering-team` or describe the work.

## Delegation

Launch specialists with the `Agent` tool. Custom subagents spawned from the main conversation start in the background by default, so wait for all results in a wave before continuing. `disallowedTools: Agent` stops specialists from spawning their own subagents.

## Worktrees

For concurrent edits, ask for worktree isolation per launch, or add `isolation: worktree` to an agent's frontmatter. Subagent worktrees branch from the repository's default branch by default. Set this in `.claude/settings.json` and commit upstream work first:

```json
{ "worktree": { "baseRef": "head" } }
```

## Limitations

- Nested specialist skills are read by path and are not registered as separate skills.
- The number of concurrent subagents is capped (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`).
- Avoid `$` followed by a digit in `SKILL.md`; Claude Code substitutes it.
- `claude plugin validate .claude/agents` checks agent frontmatter (v2.1.233+).
