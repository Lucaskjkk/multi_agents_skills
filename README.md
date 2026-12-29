# AI Engineering Team

A portable engineering workflow packaged as an [Agent Skill](https://agentskills.io/specification). A Chief Engineer orchestrator selects the specialists a request needs and takes the work through discovery, architecture, planning, implementation, integration, QA, security review and delivery, with shared documents, approval gates and recorded evidence.

It works in Claude Code, Codex, Cursor, OpenCode, T3 Code and other harnesses that read Agent Skills.

## Architecture

```mermaid
flowchart TD
    U[User request] --> O[Chief Engineer<br/>SKILL.md]
    O --> W[Workflows]
    O <--> C[Control plane<br/>core/policy.json + teamctl]
    C <--> M[(project-context/<br/>documents + ledger)]
    O --> D{Native subagents<br/>available?}
    D -- yes --> A[Harness adapter<br/>aet-* subagents]
    D -- no --> I[Sequential inline execution]
    A --> S[Specialist skills]
    I --> S
    S --> R[Shared rules and templates]
    S <--> M
    S -- handoff --> O
```

```mermaid
flowchart LR
    1[Discovery] --> 2[Architecture] --> 3[Planning] --> 4[Implementation] --> 5[Integration] --> 6[QA] --> 7[Security] --> 8[Delivery]
    6 -. defects .-> 4
    7 -. defects .-> 4
```

- **Skills** hold the instructions. Ten specialists cover product, architecture, backend, frontend, database, QA, security, DevOps, ML and documentation.
- **The control plane** (`scripts/teamctl.py`, standard-library Python) makes selection, scheduling, approvals and gates deterministic. It runs checks itself and stores their exit codes.
- **Adapters** register each specialist as a subagent in a given harness. Without subagents the same plan runs sequentially in one session.

## Installation

Requires Python 3.9 or newer for the installer and control script.

### Download the ZIP

**[Download ai-engineering-team.zip](https://github.com/Lucaskjkk/multi_agents_skills/raw/main/dist/ai-engineering-team.zip)**

Extract it and open a terminal in the `ai-engineering-team` folder. You can also `git clone https://github.com/Lucaskjkk/multi_agents_skills.git`.

### Run the installer

```bash

# One project
python3 scripts/install.py install --harness claude-code --target /path/to/project

# All projects for your user
python3 scripts/install.py install --harness codex --scope user
```

`--harness` accepts `claude-code`, `codex`, `cursor`, `opencode` and `generic`. For T3 Code, install for the provider you use in it. Add `--dry-run` to preview or `--no-agents` to skip subagent registration. Rerun `install` to upgrade and use `uninstall` to remove. The installer only replaces files it created.

Cursor and OpenCode also read `.claude/skills/`, so installing for several harnesses can list the skill more than once.

To install by hand, put the extracted `ai-engineering-team` folder inside your harness's skills directory, such as `.claude/skills/` or `.agents/skills/`. Keep the folder name. From a git checkout, copy `SKILL.md`, `LICENSE`, `core`, `scripts`, `skills`, `workflows`, `rules`, `templates` and `adapters` into a folder with that name.

## Usage

Ask for the work in plain language, for example "Start a new project: fleet management platform" or "Investigate why checkout fails". See [examples/USAGE.md](examples/USAGE.md) and the [sample project](examples/sample-project/README.md).

| Mode | Behavior |
| --- | --- |
| `planning` | Requirements, architecture and plan only. |
| `supervised` (default) | Full workflow, with approval of the architecture, the plan and sensitive work. |
| `autonomous` | Full workflow within the approved scope. |

Every mode requires human approval for destructive operations, production deploys, irreversible database changes, changes to secrets or external infrastructure, and significant out-of-scope changes.

## Layout

| Path | Contents |
| --- | --- |
| `SKILL.md` | Orchestrator entry point |
| `skills/` | Specialist skills |
| `workflows/` | new-project, new-feature, refactoring, debugging, code-review |
| `rules/` | Protocol, orchestration procedure and engineering standards |
| `core/`, `scripts/` | Policy, control script, installer |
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

The control plane enforces process and evidence. It cannot judge design quality, and its ledger is a local file. Keep your harness's permission controls on for operations that must be impossible without consent. See [adapters/README.md](adapters/README.md) for platform limits.

## License

[MIT](LICENSE)
