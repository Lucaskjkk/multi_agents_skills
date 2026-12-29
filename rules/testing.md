# Testing rules

- Implementers write unit tests for their own logic. QA owns cross-module, end-to-end and acceptance testing.
- Map each acceptance criterion to at least one test or recorded manual check.
- Prefer many fast unit tests, fewer integration tests at real boundaries, and a small number of end-to-end tests for critical paths.
- Cover failure paths, boundaries and permission denials as well as the happy path.
- Keep tests deterministic: control time, randomness, network and shared state.
- Every bug fix gets a regression test that fails before the fix.
- Before refactoring, capture current behavior with tests.
- Use coverage to find gaps. Do not chase a number with assertion-free tests.
- Run the project's lint, format, type-check and build commands.
- Report actual results. A check that could not run is `not-run`, with the reason.
