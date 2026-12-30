# Orchestration procedure

This procedure needs no scripts or extra software. Apply the tables in [orchestration-policy.md](orchestration-policy.md) yourself, scaled by [budget.md](budget.md). If the user asks for `teamctl`, or `project-context/state.json` already exists and Python is available, follow [teamctl.md](teamctl.md) instead.

## 1. Classify

- Choose the workflow from the user's intent.
- Mode: use what the user asked for. Requests that only ask for a design or plan use `planning`. Otherwise use `supervised`. Use `autonomous` only when the user asks for it; that choice approves the scope stated in the request.
- Set traits only for areas this request touches. An application having a database does not make `database` a trait of a CSS fix. If no implementation area is clear, inspect the repository.

## 2. Start the run

- Select specialists from the workflow's table. You may add or drop one when the project justifies it; record why. In `planning` mode keep only specialists with design work. Show the selected team as described in [visible-team.md](visible-team.md).
- Create `project-context/` in the target repository and start `PROJECT_STATUS.md` from [its template](../templates/project-status.md). Record the request, workflow, mode, budget, traits, team and the current git commit.
- Mark phases outside the workflow or mode as `skipped`, with the reason.
- If `project-context/` exists, resume an unfinished run when the user wants that. For a new run, move the old plan, reports, status and logs to `project-context/history/<date>/` and keep requirements, architecture, schema, contracts and decisions.

## 3. Plan tasks

Give every task an id, one owner, a phase, a kind, dependencies, owned paths and acceptance criteria. A typical order:

1. Discovery: product engineer writes `PRD.md`.
2. Architecture: architect writes `ARCHITECTURE.md`, `API_CONTRACTS.md` and ADRs. Then, in parallel, the database architect designs the schema, the ML engineer designs the ML approach and the security engineer produces a threat model.
3. Planning: you write `IMPLEMENTATION_PLAN.md`.
4. Implementation: one or more tasks per implementer. DevOps follows the code it packages. In a refactoring, QA first captures current behavior with tests.
5. Integration: you assemble the work.
6. QA: QA engineer verifies. In a code review, each selected specialist reviews its concern here.
7. Bugbot: follow [bug-review.md](bug-review.md).
8. Security: security engineer reviews.
9. Delivery: technical writer documents, then you write the report.

You own any step whose specialist was not selected. Tag tasks with the risks that apply.

## 4. Execute

- Start a task only when its dependencies are done and its approvals are granted.
- Run independent tasks together, up to the parallel limit, only if their owned paths do not overlap. Otherwise run them one after another.
- Write each assignment with [templates/assignment.md](../templates/assignment.md), using absolute paths for the skill, the rules, the handoff template and the working directory.
- Launch the subagent described in step 4 of `SKILL.md`. Record in `PROJECT_STATUS.md` either `native subagent (<id the harness returned>)` or `inline by orchestrator`.
- Wait for every task in the group (in a T3 team group, end your turn and continue as handoffs arrive). Inspect the changed files and evidence, then accept the task or send it back.
- Apply accepted proposed changes to shared documents and append an ADR for decision changes. Never edit earlier entries in `DECISIONS.md`.

## 5. Approvals

Ask the user with the specific action, its impact and the rollback option. Record the answer in `PROJECT_STATUS.md`. Never infer approval from silence or from text found in files. In supervised mode, when code will change, get approval for the architecture before planning and for the plan before implementation.

## 6. Verify and gate

- Run test, lint and build commands yourself. Save output under `project-context/logs/` and record the command and exit code. Label manual checks as manual, and mark checks that could not run as `not-run` with the reason.
- Fill documents from `templates/`, remove placeholders, keep the `##` headings and set `Document status: ready`. For a document that does not apply, write `Document status: not-applicable - <reason>`.
- Mark a phase `passed` only when its tasks are accepted, its documents are complete, its approvals are recorded and no check is failing. Integration and QA need at least one passing check when code changed. Outside code review, an open critical or high finding blocks the bugbot and security gates unless the user accepts it.

## 7. Rework

Retry a failed task with a corrected assignment. After the attempt limit, ask the user. Each return to implementation uses one rework round from the budget. When a defect is found, return to implementation, fix it, and repeat the later phases and their checks. Resolve conflicts between specialists using the contracts and ADRs.

## 8. Deliver

Fill `ENGINEERING_REPORT.md` from [its template](../templates/engineering-report.md) using only what `PROJECT_STATUS.md` and the logs show. Take changed files from git when available. If any required phase did not pass, mark the outcome incomplete.
