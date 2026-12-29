# Workflow: code review

**Use when** the user asks for a review, audit or assessment of code, architecture or risk. No source code is changed.

## Phases

1. **Discovery.** Record the scope, the revision reviewed and the evaluation criteria in `PRD.md`.
2. **Planning.** Split the review by concern so reviewers do not duplicate each other.
3. **QA.** Reviewers inspect independently and in parallel where possible. Running existing read-only checks is allowed. Collect findings in `TEST_REPORT.md`, using [templates/review-report.md](../templates/review-report.md) for layout inside its sections.
4. **Bug review.** Run Bugbot, or the bug-hunter fallback, on the changes. See [bug-review.md](../rules/bug-review.md).
5. **Security.** Review security concerns. Record findings in `SECURITY_REVIEW.md`. In this workflow findings are the deliverable, so they do not block the gate.
6. **Delivery.** Merge duplicates, rank by severity and give a verdict. Offer to implement fixes as a separate run.

Every finding needs a location and evidence. Leave out matters of taste.
