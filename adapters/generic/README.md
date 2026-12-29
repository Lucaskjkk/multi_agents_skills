# Other harnesses and ADEs

```bash
python3 scripts/install.py install --harness generic --target /path/to/project
```

This copies the bundle to `.agents/skills/ai-engineering-team/`. If your harness looks elsewhere, copy that directory there and keep the name `ai-engineering-team`. If it has no skill support, tell the agent: "Read and follow /abs/path/ai-engineering-team/SKILL.md".

With a subagent tool, pass each subagent the full assignment. Without one, use `--strategy sequential` and inline execution.

To add an adapter, extend `HARNESSES` and `adapter()` in `scripts/install.py` using only fields from that harness's documentation.
