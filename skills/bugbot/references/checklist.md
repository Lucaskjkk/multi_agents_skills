# Bug checklist

## Logic

- Inverted or incomplete conditions, wrong operator precedence, off-by-one bounds
- Null, empty, zero, negative and very large inputs
- Unreachable branches, missing `return` or `await`, copy-paste mistakes between similar blocks
- Floating point for money, time zones, date boundaries, text encoding

## Errors and resources

- Swallowed exceptions and ignored error returns
- Partial updates left behind after a failure
- Files, connections, timers and listeners that are never released
- Missing timeouts, unbounded retries, retries of non-idempotent operations

## Concurrency and state

- Check-then-act sequences without a lock or transaction
- Shared mutable state, stale caches, duplicate event handling
- Invalid state transitions and state that is not reset

## Contracts and compatibility

- Changed signatures, defaults or response shapes with callers left behind
- Removed or renamed fields still read elsewhere
- Migrations that break the currently running code or existing rows
- New configuration that is missing in some environments

## Interface

- Stale closures, effects with wrong dependencies, responses applied out of order
- Double submission and forms that lose input on error

## Performance

- Queries or network calls inside loops, unbounded result sets, accidental quadratic work on large inputs

## Tests

- Assertions that cannot fail, mocks that hide the behavior under test, deleted coverage
