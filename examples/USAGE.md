# Usage examples

Speak normally. If your harness does not pick up the skill, name it: `/ai-engineering-team` (Claude Code, Cursor), `$ai-engineering-team` (Codex, T3 Code) or `@ai-engineering-team` (OpenCode).

| You say | Workflow | Mode | Likely team |
| --- | --- | --- | --- |
| Start a new project: fleet management platform. | new-project | supervised | product, architect, backend, frontend, database, QA, bugbot, writer |
| Design the architecture for a multi-tenant SaaS. | new-project | planning | product, architect, database, security |
| Implement a new authentication module. | new-feature | supervised | backend, QA, bugbot, security |
| Review the architecture and identify technical risks. | code-review | supervised | architect, QA, bugbot |
| Refactor this application following Clean Architecture. | refactoring | supervised | architect, QA, bugbot, and the owners of the affected code |
| Build an ML pipeline for vehicle failure prediction. | new-project | supervised | product, architect, ML, QA, bugbot |

The orchestrator adjusts the team after inspecting your repository and, in T3 Code, shows that team in the sidebar automatically.

## Steering a run

- "Use autonomous mode. Build a CLI that converts CSV to JSON."
- "Plan only; don't touch the code. Add CSV export to the reports page."
- "I approve the architecture. Go ahead."
- "Run bugbot on my branch changes." (only the bug review)
- "Use the economy budget." or "Save tokens on this."
- "Resume the run in project-context."
- "Do this sequentially without subagents."

## Trying the optional control script

```bash
python3 scripts/teamctl.py route "Build a REST API with authentication"
python3 scripts/teamctl.py select --workflow new-project --traits backend,frontend,database --strategy parallel
```
