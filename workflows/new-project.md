# Workflow: new project

**Use when** the user wants a new application, service, platform or pipeline, or the design of one.

## Phases

1. **Discovery.** Identify users, core use cases, scale, constraints and deployment target. Ask only about unknowns that change the architecture. Output `PRD.md`.
2. **Architecture.** Choose the stack and structure, define contracts and the data model, and record ADRs. For security-relevant projects add a threat model.
3. **Planning.** Create one early scaffolding task for the repository skeleton and shared tooling. Make later tasks depend on it. Assign real directories.
4. **Implementation.** Build against the contracts. Run independent modules in parallel when supported.
5. **Integration.** Assemble modules, apply migrations to a disposable database, and exercise one path end to end.
6. **QA.** Run the full suite and validate every acceptance criterion.
7. **Bug review.** Run Bugbot, or the bug-hunter fallback, on the changes. See [bug-review.md](../rules/bug-review.md).
8. **Security.** Review the delivered system.
9. **Delivery.** Provide setup instructions that were actually tried.

## Watch for

- Building for imagined scale.
- Parallel tasks that both edit manifests or lockfiles.
