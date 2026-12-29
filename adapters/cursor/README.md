# Cursor

Current documentation calls this product Grok Build. These paths are for the Agents Window, editor, legacy `cursor-agent` CLI and Cloud Agents.

```bash
python3 scripts/install.py install --harness cursor --target /path/to/project
python3 scripts/install.py install --harness cursor --scope user
```

Installs `.cursor/skills/ai-engineering-team/` and `.cursor/agents/aet-*.md`. Invoke with `/ai-engineering-team`.

## Delegation

Launch specialists through the subagent tool. Several launches in one message run in parallel. Subagents share the checkout unless you ask for each to run in its own isolated environment.

## Limitations

- Skill discovery is recursive, so the nested specialist skills may also be listed. Their descriptions direct use through the orchestrator.
- User-level subagents in `~/.cursor/agents/` are not read by the legacy CLI or hosted Cloud Agents. Commit project-level files for those.
- The separate Grok Build Terminal UI (`grok`) reads `.grok/agents/` and `.grok/skills/`. This adapter does not target it; `~/.agents/skills/` is shared by both surfaces for skills.
- Admin and plan restrictions can override a configured model.
