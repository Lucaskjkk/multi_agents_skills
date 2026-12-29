# System design

This document records the research done before implementation, the resulting architecture, and the phased build plan. Platform facts were checked against vendor documentation on 2026-12-29. Sources are listed in [adapters/README.md](../adapters/README.md).

## 1. Findings from research

**Agent Skills specification.** A skill is a directory with a `SKILL.md` whose frontmatter has `name` and `description`. `name` is 1–64 characters of `a-z0-9-` and must match the directory. Optional fields are `license`, `compatibility`, `metadata` (string to string) and the experimental `allowed-tools`. Bodies should stay under 500 lines and load supporting files on demand.

**Harnesses.** Claude Code, Codex, OpenCode and Cursor all discover Agent Skills and all support custom subagents, each with its own location and file format. T3 Code drives those harnesses and adds its own `delegate_task` tool. Details differ in ways that affect the design:

- Claude Code and OpenCode discover only the outer skill of a nested layout. Cursor walks skill directories recursively.
- Codex CLI 0.176+ omits skill descriptions from the initial list by default, and Codex custom agents cannot narrow the parent's sandbox.
- Claude Code worktree isolation branches from the default branch unless `worktree.baseRef` is `"head"`.
- OpenCode V2 subagents always run in the background.

## 2. Architecture decisions

| Decision | Reason |
| --- | --- |
| One installable bundle containing the orchestrator, nested specialist skills and shared references | Relative links between specialists and shared rules keep working after installation. The orchestrator is the single entry point. |
| The bundle is installed as a directory named `ai-engineering-team` | Satisfies the rule that `name` matches the directory, whatever the checkout is called. |
| Specialists are loaded by file path | Works whether or not the harness discovers nested skills. |
| A machine-readable policy (`core/policy.json`) drives routing, selection, phases, scheduling and approvals | These decisions can be tested deterministically. The Markdown reference is generated from the same file. |
| `scripts/teamctl.py` uses only the Python standard library (3.9+) | Runs in most development environments without installing anything. Every control also has a manual procedure. |
| Harness adapters are thin generated wrappers | Instructions live once in the skills. Adapters only register an execution slot. |
| The orchestrator is the only writer of shared context during parallel work | Prevents concurrent edits to `project-context/`. |
| Checks executed through `teamctl run-check` record the real exit code and log | A gate cannot pass on an unsupported claim. Self-reported checks are labelled as such. |
| Default mode is `supervised` | Autonomy is opt-in. |

The default path was later changed so that users need neither Python nor registered subagents: the orchestrator applies the generated policy reference and launches built-in subagents. `teamctl` and the `aet-*` adapters remain optional.

## 3. Components

1. **Entry skill** (`SKILL.md`): the Chief Engineer procedure.
2. **Specialist skills** (`skills/`): role-specific instructions with a shared section contract.
3. **Workflows** (`workflows/`): how each kind of request uses the lifecycle.
4. **Rules** (`rules/`): shared protocol and engineering standards.
5. **Control plane** (`core/policy.json`, `scripts/teamctl.py`): deterministic decisions and the run ledger.
6. **Templates** (`templates/`): the shape of every shared artifact.
7. **Adapters** (`adapters/`): per-harness subagent registration and notes.
8. **Validation** (`tests/`): scenario and conformance tests.

## 4. Runtime flow

1. The orchestrator reads the request and the repository, then classifies workflow, mode and traits.
2. `teamctl init` selects specialists, drafts a task graph and creates `project-context/`.
3. The orchestrator refines the task graph. `teamctl plan` validates it and computes execution waves.
4. For each task the orchestrator dispatches an assignment, natively or inline, and reviews the handoff.
5. `teamctl gate` closes each phase only when its tasks, documents, approvals and checks are in order.
6. `teamctl report` renders the engineering report from the ledger.

## 5. Known limits

- The control plane checks structure and evidence. Judging whether a design is good remains with the model and the human.
- The ledger is a local file. It prevents accidental misreporting and is not tamper-proof.
- Approval records rely on the orchestrator recording the user's answer faithfully. Harness permission systems remain the hard boundary.
- Keyword routing is a cross-check. The orchestrator makes the final classification.

## 6. Build plan

1. Research and design.
2. Policy and control plane.
3. Rules, workflows, templates.
4. Orchestrator and specialist skills.
5. Adapters and installer.
6. Validation suite and sample project.
7. README and requirements audit.
