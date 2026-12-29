# Product requirements

Document status: ready

## Problem and goals

Track stock counts per SKU inside one process.

## Users

Developers embedding the library.

## Scope

Adding, removing and counting stock.

## Out of scope

Persistence, networking, user interface.

## Functional requirements

- FR-1 (must): add stock for a SKU.
- FR-2 (must): remove stock without going negative.

## Non-functional requirements

- NFR-1: no third-party dependencies.

## Business rules

- BR-1: quantities must be positive and stock cannot go below zero.

## Acceptance criteria

- AC-1 (FR-1, FR-2): Given 5 units, when 2 are removed, then 3 remain.
- AC-2 (FR-2): Given no stock, when a removal is attempted, then it is rejected.

## Assumptions and open questions

Assumed a single-threaded caller.
