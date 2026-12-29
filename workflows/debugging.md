# Workflow: debugging

**Use when** the user reports a failure or asks why something misbehaves. The architecture phase is skipped.

## Phases

1. **Discovery.** Record observed and expected behavior, reproduction steps and environment in `PRD.md`. Mark irrelevant sections "Not applicable to this investigation". If the user wants only a diagnosis, use `planning` mode and put the diagnosis in the plan.
2. **Planning.** Investigate: reproduce, form hypotheses, test them with evidence. Record the root cause and the fix plan in `IMPLEMENTATION_PLAN.md`.
3. **Implementation.** Add a regression test that fails, then make the smallest fix for the root cause. Look for the same defect elsewhere.
4. **Integration.** Repeat the original reproduction.
5. **QA.** Run the regression test and surrounding suite.
6. **Bug review.** Run Bugbot, or the bug-hunter fallback, on the changes. See [bug-review.md](../rules/bug-review.md).
7. **Security.** Check whether the defect or fix has security impact.
8. **Delivery.** Report root cause, evidence, fix and prevention.

If the defect cannot be reproduced, report what was tried and stop before changing code.
