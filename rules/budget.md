# Usage budget

Every subagent re-reads context and spends the user's tokens. Keep runs proportionate. The limits for each level are in the Budgets table of [orchestration-policy.md](orchestration-policy.md).

## Choose a level

Use the level the user asks for, in any wording ("save tokens", "go cheap", "modo econômico", "full team"). Otherwise:

- `economy` for small, contained work: a bug fix, a small feature, a narrow review.
- `balanced` for everything else.
- `full` only when the user asks for it.

Tell the user the level and its subagent limit in one line when you start.

## What each level changes

| | economy | balanced | full |
| --- | --- | --- | --- |
| Who works | You, inline. In T3 Code the selected specialists still appear in the group | You, plus subagents for the most valuable tasks | Subagents for substantial tasks |
| Documents | One file, `project-context/RUN.md` | The standard files, a few lines per section | The standard files in full |
| Design-time reviews | Skipped unless auth, multi-tenant or sensitive data is involved | One combined design review at most | As planned |
| Checks after a fix | Affected tests, then the relevant suite once | Affected tests, then the full suite once | Full suite |

In `economy`, write `RUN.md` with short sections for goal and acceptance criteria, plan, status and approvals, checks with exit codes, findings, and outcome. This replaces the standard document set. Do not read every specialist skill; read only the ones for the main work and the bugbot checklist.

In `balanced`, spend launches first on independent review (bugbot and security, which one subagent may cover together) and then on large implementation tasks that can run in parallel. Do discovery, planning, small tasks and documentation inline. Group related tasks for the same specialist into one launch.

No level removes tests, the bug review, the security check or required approvals.

## Limits

- Count every subagent launch, including retries, in the status file.
- When the launch limit is reached, continue inline or ask the user whether to extend it.
- When the rework limit is reached, stop fixing, report what is still open and ask whether to continue.
- For a very large request, propose delivering it in stages and start with the first.
- If the harness warns that usage or context is running low, save progress to the status file and pause.
- You usually cannot see exact token usage. Do not invent numbers.

## Habits that save tokens

- Read each instruction file once. Open only the workflow, skills and rules in use.
- Explore with searches and read only the relevant parts of files. Skip dependencies, build output and generated files.
- Give subagents the specific files and facts they need so they do not rediscover the project.
- Keep handoffs and documents brief. Do not repeat code or logs in them.
- Send long command output to a log file and read only the summary or the failure.
- Review a subagent's work by sampling the diff. Do not redo the task.
- Reuse a running or finished subagent for follow-ups when the harness supports resuming.
- Use a cheaper model or lower effort for simple subagent tasks when the harness lets you choose.
