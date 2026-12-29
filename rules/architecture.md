# Architecture rules

- Derive every architectural decision from a stated requirement or constraint and cite it.
- Choose the simplest structure that meets current requirements. Start with a single deployable and clear modules unless requirements demand more.
- Keep the existing stack in an existing project unless there is a recorded reason to change it.
- Use Clean Architecture or hexagonal layering when domain logic is substantial, long-lived, or must be isolated from infrastructure. Use Domain-Driven Design when the domain has rich rules and a shared vocabulary. For simple CRUD, a thin layered or framework-conventional structure is enough.
- Make dependency direction explicit. Modules talk through their public interfaces.
- Apply SOLID and separation of concerns in proportion to the code. Add an abstraction when a second implementation or a test seam needs it.
- Define contracts between independently built parts before parallel work starts.
- Design security, observability and testability in from the start.
- Set performance targets from requirements. Measure before optimizing.
- Record significant decisions as ADRs with at least two options.
