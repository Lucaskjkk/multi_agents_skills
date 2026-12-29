# Coding standards

- Follow the repository's formatter, linter, naming and layout.
- Keep functions and modules focused. Prefer clear code over clever code.
- Remove duplicated knowledge. Tolerate incidental similarity when merging it would couple unrelated things.
- Validate input at trust boundaries. Handle errors explicitly and keep their context.
- Keep business logic separable from I/O so it can be tested.
- Read configuration from the environment or the project's config mechanism.
- Emit structured logs at meaningful boundaries, without secrets or personal data.
- Avoid unbounded queries, N+1 access and blocking calls on hot paths.
- Add a dependency only when it clearly pays for its maintenance and security cost.
- Leave no dead code, debug output or unexplained TODOs.
- Keep each change limited to the task.
