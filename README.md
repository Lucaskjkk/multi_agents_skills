# AI Engineering Team

A portable engineering workflow packaged as an [Agent Skill](https://agentskills.io/specification). A Chief Engineer orchestrator selects the specialists a request needs and takes the work through discovery, architecture, planning, implementation, integration, QA, bugbot review, security review and delivery, with shared documents, approval gates and recorded evidence.

It works in Claude Code, Codex, Cursor, OpenCode, T3 Code and other harnesses that read Agent Skills.

## Architecture

```mermaid
flowchart TD
    U[User request] --> O[Chief Engineer<br/>SKILL.md]
    O --> W[Workflows]
    O --> C[Policy<br/>selection, phases, approvals]
    O <--> M[(project-context/<br/>documents + ledger)]
    O --> D{Native subagents<br/>available?}
    D -- yes --> A[Harness subagents]
    D -- no --> I[Sequential inline execution]
    A --> S[Specialist skills]
    I --> S
    S --> R[Shared rules and templates]
    S <--> M
    S -- handoff --> O
```

```mermaid
flowchart LR
    1[Discovery] --> 2[Architecture] --> 3[Planning] --> 4[Implementation] --> 5[Integration] --> 6[QA] --> 9[Bugbot] --> 7[Security] --> 8[Delivery]
    9 -. defects .-> 4
    6 -. defects .-> 4
    7 -. defects .-> 4
```

- **Skills** hold the instructions. Eleven specialists cover product, architecture, backend, frontend, database, QA, bugbot, security, DevOps, ML and documentation.
- **The policy** (`rules/orchestration-policy.md`, generated from `core/policy.json`) defines selection, phases and approvals.
- **Delegation** uses the harness's built-in subagents. Without subagents the same plan runs sequentially in one session.
- **Optional extras** for those who want them: the `teamctl` script, which enforces the same policy in Python, and pre-registered `aet-*` subagents.

## Installation

No extra software is required. **[Download ai-engineering-team.zip](https://github.com/Lucaskjkk/multi_agents_skills/raw/main/dist/ai-engineering-team.zip)**, extract it and copy the `ai-engineering-team` folder into your skills directory. See [INSTALL.md](INSTALL.md).

In T3 Code, send this message ([tutorial em português](docs/TUTORIAL-T3.md)):

```text
Download https://github.com/Lucaskjkk/multi_agents_skills/raw/main/dist/ai-engineering-team.zip, read what's inside and install the ai-engineering-team folder in my skills. For Claude that's ~/.claude/skills, for Codex ~/.agents/skills. Don't change anything else. Tell me when you're done.
```

Then open the command palette (`Ctrl+K` or `Cmd+K`), run **Restart agent session** (or start a new thread on mobile), and type `/ai-engineering-team`.

Turn on **Settings → Labs → Thread groups**. Then each call to the skill shows the project manager and only the specialists that request needs, in one group on desktop and mobile.

### Optional installer

To also register named `aet-*` subagents, use the Python 3.9+ installer:

```bash
python3 scripts/install.py install --harness claude-code --target /path/to/project
python3 scripts/install.py install --harness codex --scope user
```

`--harness` accepts `claude-code`, `codex`, `cursor`, `opencode` and `generic`. Add `--dry-run` to preview. Rerun `install` to upgrade and use `uninstall` to remove.

## Usage

Ask for the work in plain language, for example "Start a new project: fleet management platform" or "Investigate why checkout fails". See [examples/USAGE.md](examples/USAGE.md) and the [sample project](examples/sample-project/README.md).

| Mode | Behavior |
| --- | --- |
| `planning` | Requirements, architecture and plan only. |
| `supervised` (default) | Full workflow, with approval of the architecture, the plan and sensitive work. |
| `autonomous` | Full workflow within the approved scope. |

Usage budgets control token spend:

| Budget | Subagent launches | Use |
| --- | --- | --- |
| `economy` | 0 | Small tasks. One agent, one short document. |
| `balanced` (default) | 4 | Most work. |
| `full` | 12 | Only on request. |

See [rules/budget.md](rules/budget.md).

Every mode requires human approval for destructive operations, production deploys, irreversible database changes, changes to secrets or external infrastructure, and significant out-of-scope changes.

## Layout

| Path | Contents |
| --- | --- |
| `SKILL.md` | Orchestrator entry point |
| `skills/` | Specialist skills |
| `workflows/` | new-project, new-feature, refactoring, debugging, code-review |
| `rules/` | Protocol, orchestration procedure and engineering standards |
| `core/`, `scripts/` | Policy source and optional scripts |
| `templates/` | Document, ADR, assignment and handoff templates |
| `adapters/` | Harness setup, limitations and generated subagents |
| `dist/` | Downloadable ZIP |
| `examples/` | Usage and a completed sample run |
| `tests/` | Validation suite and scenarios |
| `docs/` | [Design](docs/DESIGN.md), [extending](docs/EXTENDING.md), [audit](docs/AUDIT.md) |

## Validation

```bash
python3 -m unittest discover -s tests
```

After changing `core/policy.json`, run `python3 scripts/install.py generate`. After any change to packaged files, rebuild the ZIP with `python3 scripts/package.py`.

## Limitations

By default the agent applies the gates itself, so enforcement depends on the model following them. The optional `teamctl` script checks process and evidence mechanically. Keep your harness's permission controls on for operations that must be impossible without consent. See [adapters/README.md](adapters/README.md) for platform limits.

## License

[MIT](LICENSE)
