# Workflow: new feature

**Use when** the user wants new behavior in an existing codebase.

## Phases

1. **Discovery.** Inspect the affected code and existing docs. Extend `PRD.md` with the feature's requirements and acceptance criteria. Keep it brief for small features.
2. **Architecture.** Describe how the feature fits the existing design. Update contracts and schema only where they change. If nothing structural changes, say so in `ARCHITECTURE.md` and add a short decision entry.
3. **Planning.** Scope owned paths tightly to the affected modules.
4. **Implementation.** Follow existing patterns.
5. **Integration.** Verify the feature inside the running application and check backward compatibility.
6. **QA.** Run new tests and the relevant regression suite.
7. **Bug review.** Run Bugbot, or the bug-hunter fallback, on the changes. See [bug-review.md](../rules/bug-review.md).
8. **Security.** Focus on the new surface.
9. **Delivery.** Summarize the change and any migration or configuration steps.
