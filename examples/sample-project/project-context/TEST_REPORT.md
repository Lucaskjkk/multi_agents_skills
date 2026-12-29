# Test report

Document status: ready

## Summary

All 3 unit tests passed.

## Executed checks

| Check | Command | Result | Evidence |
| --- | --- | --- | --- |
| unit | `python3 -B -m unittest discover -s app` | passed | `logs/002-unit.log` |

## Acceptance validation

| Criterion | Result | Evidence |
| --- | --- | --- |
| AC-1 | passed | test_add_and_remove |
| AC-2 | passed | test_rejects_overdraw |

## Coverage

Not measured. Every public method is exercised.

## Not verified

Concurrent access.
