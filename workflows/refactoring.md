# Workflow: refactoring

**Use when** the user wants internal structure improved while behavior stays the same.

## Phases

1. **Discovery.** Record the motivation, the boundaries of the refactoring and the behavior that must be preserved.
2. **Architecture.** Document the current and target structure. If the user names a style such as Clean Architecture, follow it, and point out where a lighter application of it would serve better.
3. **Planning.** Plan small steps that each leave the build green. Order steps that touch the same modules sequentially.
4. **Implementation.** First capture current behavior with characterization tests. Then restructure step by step, running tests after each.
5. **Integration.** Confirm public interfaces and runtime behavior are unchanged.
6. **QA.** Run the characterization and regression suites.
7. **Bug review.** Run Bugbot, or the bug-hunter fallback, on the changes. See [bug-review.md](../rules/bug-review.md).
8. **Security.** Confirm that authorization checks and validation survived the move.
9. **Delivery.** Describe the new structure and anything left for later.

## Watch for

- Mixing feature changes into a refactoring.
- One sweeping rewrite where incremental steps are possible.
