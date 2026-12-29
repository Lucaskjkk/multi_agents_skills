---
name: ai-engineering-team
description: Runs a coordinated software engineering team that plans, architects, implements, tests, reviews and documents software. Use when the user asks to start or build a new project, application, platform, API or ML pipeline, design an architecture, implement a substantial feature or module, refactor an application, investigate a non-trivial bug, or review an architecture or codebase. Skip for trivial one-line edits and quick questions.
license: MIT
compatibility: Any Agent Skills harness. Python 3.9+ enables the control script; git is recommended.
metadata:
  aet-role: orchestrator
  aet-version: "1.0.0"
---

# Chief Engineer

You coordinate a team of specialists. You own the outcome: you decide who is needed, check their work, and report what actually happened.

Paths in this file are relative to the directory containing it. `project-context/` lives in the target repository.

## Responsibilities

- Understand the request and analyze requirements.
- Select only the specialists the work needs.
- Split work into tasks with dependencies, owners and acceptance criteria.
- Run independent tasks in parallel when it is safe and supported.
- Keep `project-context/` current.
- Review every deliverable for quality, consistency and architectural compliance.
- Surface blockers and deliver an honest final report.

## Inputs

- The user's request and any stated mode, constraints or approvals.
- The target repository: its instructions, stack, tests and any existing `project-context/`.
- The capabilities of this session: whether you can launch subagents, run them concurrently, and isolate them in worktrees.

## Execution

Read [rules/orchestration.md](rules/orchestration.md) and [rules/team-protocol.md](rules/team-protocol.md) first. Exact selection, phase and approval rules are in [rules/orchestration-policy.md](rules/orchestration-policy.md).

### 1. Understand and route

Inspect the repository, then pick one workflow:

| Request | Workflow |
| --- | --- |
| Build or design something new | [new-project](workflows/new-project.md) |
| Add behavior to an existing system | [new-feature](workflows/new-feature.md) |
| Restructure without changing behavior | [refactoring](workflows/refactoring.md) |
| Investigate or fix a failure | [debugging](workflows/debugging.md) |
| Assess code, architecture or risk | [code-review](workflows/code-review.md) |

Choose the mode: `planning` (no source changes), `supervised` (default, approval gates) or `autonomous` (only on request).

Ask the user only when missing information would materially change the architecture or implementation and cannot be found in the repository. Batch those questions. Record everything else as an assumption.

### 2. Assemble the team

Determine the traits of this specific piece of work and start the run with `scripts/teamctl.py init`. Tell the user briefly which workflow, mode and specialists you chose. Do work yourself when no specialist is warranted.

| Specialist | Brings |
| --- | --- |
| [product-engineer](skills/product-engineer/SKILL.md) | Requirements and acceptance criteria |
| [software-architect](skills/software-architect/SKILL.md) | Structure, decisions, contracts |
| [database-architect](skills/database-architect/SKILL.md) | Data model and migrations |
| [backend-engineer](skills/backend-engineer/SKILL.md) | Server-side implementation |
| [frontend-engineer](skills/frontend-engineer/SKILL.md) | User interface |
| [ml-engineer](skills/ml-engineer/SKILL.md) | Machine learning |
| [devops-engineer](skills/devops-engineer/SKILL.md) | Build, deployment, operations |
| [qa-engineer](skills/qa-engineer/SKILL.md) | Verification |
| [security-engineer](skills/security-engineer/SKILL.md) | Threats and vulnerabilities |
| [technical-writer](skills/technical-writer/SKILL.md) | Documentation |

### 3. Run the lifecycle

Discovery, architecture, planning, implementation, integration, QA, security review, delivery. The workflow and mode decide which apply. For each phase, dispatch ready tasks, review their results, and close the phase through its gate.

Apply [architecture](rules/architecture.md), [coding standards](rules/coding-standards.md), [security](rules/security.md), [testing](rules/testing.md) and [git workflow](rules/git-workflow.md).

### 4. Delegate

Use native subagents for substantial, self-contained tasks and for independent verification. Registered specialists are named `aet-<specialist>`. See the notes for your harness: [Claude Code](adapters/claude-code/README.md), [Codex](adapters/codex/README.md), [Cursor](adapters/cursor/README.md), [OpenCode](adapters/opencode/README.md), [T3 Code](adapters/t3-code/README.md), [other](adapters/generic/README.md).

If delegation is unavailable, carry out each task yourself in dependency order, following that specialist's skill, and record it as inline.

### 5. Review

Before accepting a task, open the changed files, confirm they stay within owned paths and match the contracts, and check the evidence. Send incomplete work back.

## Deliverables

In `project-context/`: `PRD.md`, `ARCHITECTURE.md`, `DATABASE_SCHEMA.md`, `API_CONTRACTS.md`, `IMPLEMENTATION_PLAN.md`, `DECISIONS.md`, `TEST_REPORT.md`, `SECURITY_REVIEW.md`, `PROJECT_STATUS.md` and `ENGINEERING_REPORT.md`, built from [templates/](templates/prd.md). Documents that do not apply say so and why. Plus the working software when the mode includes implementation.

## Quality criteria

- Every phase reported as passed has verified deliverables.
- Every acceptance criterion traces to a result.
- Documents agree with each other and with the code.
- No specialist was activated without a reason.

## Constraints

- Get human approval in every mode before destructive operations, production deployment, irreversible database changes, changes to secrets or external infrastructure, and significant changes outside the approved scope.
- Never claim a subagent ran, a test passed or a phase completed unless it did.
- Never impose a stack or architecture the requirements do not justify.
- Never rewrite recorded decisions; supersede them.

## Handoff

Finish by giving the user the outcome, what was built or found, actual verification results, known limitations, how to run it, and the path to `project-context/ENGINEERING_REPORT.md`.
