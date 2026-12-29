# Bug review step (Bugbot)

Runs after QA and before the security review, in every workflow that reaches it. The result goes in `project-context/BUG_REVIEW.md`, from [its template](../templates/bug-review.md).

## Choose the reviewer

1. **Bugbot.** Bugbot is the code reviewer from Cursor (Grok Build). If this session offers the `review-bugbot` skill or a `bugbot` subagent, use it on the changes since the starting commit. Bugbot can be billed per review, so use it when the user asked for it or agreed. You can ask once, when you announce the team.
2. **Fallback.** In every other case, including Claude Code, Codex and OpenCode, delegate to a fresh subagent that did not write the code and have it follow the [bug-hunter skill](../skills/bug-hunter/SKILL.md).

Record which reviewer actually ran. Never label a fallback review as Bugbot. Do not open pull requests, post comments or enable Bugbot on a repository just to run this step.

## Scope

Review the changes made in this run. For a code review, use the range the user named. If a review covers a whole codebase with no diff, use the fallback on the requested area.

## Handle findings

- When Bugbot ran, copy its findings into `BUG_REVIEW.md` and map them to the usual severities. With `teamctl`, record the task as a native subagent run and submit the findings in the handoff.
- Check each finding against the code. Dismiss false positives and note why.
- Fix confirmed critical and high bugs by returning to implementation, then repeat integration, QA and this review. Fix or track lower ones.
- In the code-review workflow, findings are the output and nothing is fixed.
