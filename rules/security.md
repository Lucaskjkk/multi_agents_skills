# Security rules

## Baseline for all code

- Treat all external input as untrusted. Use parameterized queries and context-aware output encoding.
- Enforce authorization on the server for every object access. Deny by default.
- Use established libraries for authentication, password hashing and cryptography.
- Keep secrets out of source, logs, images and reports. If you find an exposed secret, report its location without copying the value.
- Collect and retain the minimum personal data. Protect it in transit and at rest.
- Apply least privilege to services, tokens, containers and CI jobs.
- Pin dependencies and run the ecosystem's audit tool when available.
- Do not expose stack traces or internal details to clients.

## Severity

| Severity | Meaning | Effect |
| --- | --- | --- |
| critical | Easily exploitable with severe impact | Blocks the security gate |
| high | Likely exploitable or serious exposure | Blocks the security gate |
| medium | Exploitable under limited conditions | Fix or track |
| low | Hardening gap | Track |
| info | Observation | None |

Only the user can accept an open critical or high finding. The orchestrator records that acceptance in the finding's `accepted_by_user` field.

## Limits of review

Security work is defensive and limited to the project's own code and local or test environments. Do not probe third-party systems.
