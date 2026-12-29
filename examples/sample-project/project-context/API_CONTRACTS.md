# API contracts

Document status: ready

## Conventions

In-process Python API. Invalid input raises `ValueError`.

## Authentication and authorization

None.

## Operations

- `add(sku, quantity) -> int`
- `remove(sku, quantity) -> int`
- `count(sku) -> int`

## Compatibility policy

Additive changes only.
