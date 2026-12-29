# Bugbot step

Runs after QA and before the security review, in every workflow that reaches it. It always uses the built-in [bugbot skill](../skills/bugbot/SKILL.md), on every harness, and needs no external review service. The result goes in `project-context/BUG_REVIEW.md`, from [its template](../templates/bug-review.md).

## Run it

- When the budget allows a launch, delegate to a fresh subagent that did not write the code. Use the harness's general-purpose agent even if the harness has its own agent named `bugbot`.
- Give it the starting commit of the run as the base. For a code review, use the range the user named, or the branch's changes against the default branch. Without git, list the files to inspect.
- In the `full` budget, for a large change, split the review by area across parallel subagents and merge their findings into one report yourself.

## Bugbot-only requests

When the user asks only for a bug review, such as "run bugbot on this branch", use the `code-review` workflow with `bugbot` as the only specialist. Use the `economy` budget unless the user asks otherwise: do the review yourself, record it in `RUN.md` and answer with the findings. With `teamctl`, exclude the other specialists and handle the remaining phases briefly.

## Handle findings

- Check each finding against the code. Dismiss false positives and note why.
- Fix confirmed critical and high bugs by returning to implementation, then repeat integration, QA and this review. Fix or track lower ones.
- In the code-review workflow, findings are the output and nothing is fixed.
