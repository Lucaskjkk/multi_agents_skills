# T3 Code

T3 Code drives other harnesses, so there is no separate adapter. Copy the `ai-engineering-team` folder into the provider's skills directory (`~/.claude/skills` for Claude, `~/.agents/skills` for Codex, `~/.cursor/skills` for Cursor or Grok Build, `~/.config/opencode/skills` for OpenCode), then run **Restart agent session** from the command palette. Invoke with `/ai-engineering-team` or `$ai-engineering-team`.

## Delegation

- **Grouped threads (default)** appear automatically when the skill runs. The manager creates one idle thread per selected specialist so the sidebar shows the team. See [rules/t3-team.md](../../rules/t3-team.md). This needs **Settings → Labs → Thread groups**.

- **Provider-native subagents** use the provider's built-in general-purpose agent, or `aet-*` agents if installed.
- **`delegate_task`** starts a child thread, optionally on another provider or model or in an isolated git worktree. Pass the full assignment. For a linked machine, the skill must exist at the same path there, so prefer a project-level install committed to the repository.

## Limitations

- Provider-native subagents are read-only in the UI.
- A ChatGPT account connection for Codex lacks Codex subagents; the Codex CLI sign-in has them.
- OpenCode 1.x has limited support.
- A `delegate_task` child cannot exceed its parent's permission mode.
- The `:skill-name` expander pastes instructions as text, which loses the skill's base directory. Use `$`.
- The installer copies files because symlinked skill folders have caused discovery problems in the past.
