# Decisions

Document status: ready

## Log

### ADR-001: Single in-memory module

- Status: accepted
- Date: 2026-12-29
- Author: software-architect
- Supersedes: none

**Context.** Two requirements and no persistence (FR-1, FR-2, NFR-1).

**Options considered.** A single class, or a layered service with a repository interface.

**Decision.** A single class holding a dictionary.

**Consequences.** Minimal code. Adding persistence later would justify a storage interface.
