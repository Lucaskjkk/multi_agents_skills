# Requirements audit

| Requirement | Where | How it is checked |
| --- | --- | --- |
| Orchestrator and selective activation | `SKILL.md`, `rules/orchestration.md`, `rules/teamctl.md`, `core/policy.json` | Scenario tests |
| Eleven specialists with the required sections | `skills/` | `test_repository.py` |
| Nine-phase lifecycle with verified gates | `core/policy.json`, `gate_problems` | Lifecycle and gate tests |
| Engineering standards | `rules/` | Review |
| Shared project memory and decision history | `templates/`, `init`, append-only check on `DECISIONS.md` | `test_security_rework_and_decisions` |
| Agent Skills compliance | Frontmatter of all skills | `test_spec_compliance`; official `agentskills validate` on the installed bundle |
| Platform adapters and fallback | `adapters/`, `scripts/install.py` | `AdapterTests`, fallback tests |
| Three modes and mandatory approvals | `core/policy.json` | Approval and planning tests |
| Usage budgets | `rules/budget.md`, `core/policy.json` | `test_budget_limits` |
| Safe parallelism | `validate_tasks`, `schedule`, `start_blockers` | Ordering, overlap and concurrency tests |
| Natural-language routing | `routing` in policy | Scenario tests |
| Validation scenarios | `tests/scenarios/` | `ScenarioTests` |
| Installation, usage, README | `README.md`, `examples/` | Review |

## Deviations from the suggested layout

- The repository root is the bundle root. The installer copies it into a directory named `ai-engineering-team`, which the specification requires.
- ADRs are appended inside `DECISIONS.md`. The final report is `ENGINEERING_REPORT.md`.
- Extra files support the control plane: `core/`, `scripts/`, `adapters/`, `tests/`, `docs/`, additional rules and templates, and `project-context/state.json`.

## Not verified

- By default the agent applies the rules itself. The automated gate tests cover the optional `teamctl` path, which enforces the same policy.

- The adapters were written from vendor documentation and were not run inside Claude Code, Codex, Cursor, OpenCode or T3 Code.
- The tests do not measure how a given model follows the instructions. See [EXTENDING.md](EXTENDING.md) for behavioral evaluation.
- Contradiction checks cover ownership, task kinds and duplicated text. They cannot prove that prose is free of every conflict.
