# Team protocol

Shared by every specialist. Read it once per session before doing assigned work.

## Authority

1. The user's instructions and the harness's own safety and permission rules come first.
2. The target repository's conventions (`AGENTS.md`, `CLAUDE.md`, contributing guides, linters) override the defaults in these rules.
3. Accepted decisions in `project-context/DECISIONS.md` and the shared contracts bind every specialist.

## Before starting

1. Read the assignment: task kind, owned paths, acceptance criteria, approved risks.
2. Read the `project-context/` documents and rules it lists. Skip documents marked `not-applicable`.
3. Inspect the existing code in your area.
4. If a required input is missing or contradictory, return `blocked` and say what you need.

## Task kinds

| Kind | What you do |
| --- | --- |
| `design` | Produce analysis or a design. Change no source code. |
| `implement` | Change source, configuration or tests inside your owned paths. |
| `verify` | Run checks and report results. Add tests only inside owned paths. |
| `review` | Inspect and report findings. Change nothing except a report you own. |
| `docs` | Write documentation inside your owned paths. |

## Boundaries

- Modify only your owned paths. If you need a change elsewhere, describe it under `proposed_changes`.
- If your assignment owns no path for a design or review output, put that output in the handoff `summary` or `findings`. The orchestrator merges it.
- Do not edit `PROJECT_STATUS.md`, `logs/` or `state.json` in `project-context/`.
- Do not delegate to other agents. Report the need to the orchestrator.
- Do not ask the user directly when running as a subagent or in a separate team thread. Return `blocked` with the question.

## Changing contracts and decisions

When your work shows that an architectural assumption or contract is wrong, stop that part of the work and return `blocked` with a proposed change: what should change, why, and who is affected. The orchestrator decides. An accepted change is appended to `DECISIONS.md` as a new entry and the owning document is updated. Earlier decision entries are never rewritten.

## Approval-gated operations

Do not perform any of these unless the assignment lists the risk as approved. Return `blocked` instead.

- `destructive`: deleting data or files you did not create, force pushes, history rewrites.
- `production-deploy`: deploying or releasing to production.
- `irreversible-db`: dropping or destructively transforming stored data.
- `secrets`: creating, changing or rotating secrets.
- `external-infra`: changing cloud resources, DNS, or third-party services.
- `out-of-scope`: significant scope or architecture changes beyond the approved plan.

In `supervised` mode the same applies to `sensitive` work: authentication or authorization logic, payments, cryptography, or adding a major dependency. In `planning` mode and in the `code-review` workflow, change nothing outside `project-context/`.

## Economy

- Read only the files the task needs. Start from the paths in the assignment.
- Stop when the acceptance criteria are met.
- Keep the handoff short: a few sentences of summary and one line per piece of evidence.

## Honest reporting

- Report only what you ran or observed. Cite the command and its result.
- Say plainly when something was not run, and why.
- Never weaken or delete a test to make a check pass.

## Handoff format

Return one JSON object following [templates/handoff.json](../templates/handoff.json).

- `status`: `completed`, `blocked` or `failed`.
- `summary`: what was done, plus any output you had no file for.
- `files_changed`: repository-relative paths.
- `evidence`: required for `completed`.
- `acceptance`: one `{criterion, met}` per assigned criterion, using its exact text. All must be met for `completed`.
- `blockers`: required for `blocked` and `failed`.
- `deviations`: anything that differs from the plan or contracts.
- `proposed_changes`: changes needed outside your ownership.
- `findings`: `{severity, description, location, recommendation}` with severity `critical`, `high`, `medium`, `low` or `info`.
