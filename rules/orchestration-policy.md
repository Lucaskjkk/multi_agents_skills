# Orchestration policy reference

Generated from `core/policy.json` by `teamctl reference`. Do not edit by hand.

## Traits

- `backend`: Server-side code, an API, a CLI, a library or a worker is built or changed.
- `frontend`: A user interface is built or changed.
- `database`: Persistent structured storage, a schema or a migration is built or changed.
- `auth`: Authentication or authorization is involved.
- `multi_tenant`: Several tenants share the system and must be isolated.
- `sensitive_data`: Personal, financial, health or other confidential data is handled.
- `ml`: A machine learning model, training pipeline or inference path is involved.
- `deployment`: Containers, CI/CD, infrastructure, deployment or monitoring are in scope.
- `external_api`: The work consumes an independently owned API or backend.
- `complex`: Several modules, a rich domain, or demanding scale or reliability targets.
- `architecture_change`: The work changes or examines system structure, boundaries or technology choices.
- `unclear_requirements`: Requirements, business rules or acceptance criteria still need to be worked out.
- `docs`: Dedicated user or developer documentation is requested or needed.

## Lifecycle phases

| Phase | Required documents | Allowed task kinds |
| --- | --- | --- |
| discovery | PRD.md | design, review |
| architecture | ARCHITECTURE.md, DATABASE_SCHEMA.md, API_CONTRACTS.md, DECISIONS.md | design, review |
| planning | IMPLEMENTATION_PLAN.md | design, review |
| implementation | - | implement, docs, review |
| integration | - | implement, verify, docs |
| qa | TEST_REPORT.md | verify, docs, review |
| bugbot | BUG_REVIEW.md | review |
| security | SECURITY_REVIEW.md | review |
| delivery | ENGINEERING_REPORT.md | docs |

- `DATABASE_SCHEMA.md` is required only with: database.
- `API_CONTRACTS.md` is required only with: backend, external_api.
- Integration and QA need at least one passing check when code changes.

## Workflows

### new-project

Phases: discovery, architecture, planning, implementation, integration, qa, bugbot, security, delivery

| Specialist | Selected when |
| --- | --- |
| product-engineer | always |
| software-architect | always |
| database-architect | any of database |
| backend-engineer | any of backend |
| frontend-engineer | any of frontend |
| ml-engineer | any of ml |
| devops-engineer | any of deployment |
| qa-engineer | always |
| bugbot | always |
| security-engineer | any of auth, multi_tenant, sensitive_data, deployment |
| technical-writer | any of docs, complex |

### new-feature

Phases: discovery, architecture, planning, implementation, integration, qa, bugbot, security, delivery

| Specialist | Selected when |
| --- | --- |
| product-engineer | any of unclear_requirements, complex |
| software-architect | any of architecture_change, complex, multi_tenant |
| database-architect | any of database |
| backend-engineer | any of backend |
| frontend-engineer | any of frontend |
| ml-engineer | any of ml |
| devops-engineer | any of deployment |
| qa-engineer | always |
| bugbot | always |
| security-engineer | any of auth, multi_tenant, sensitive_data |
| technical-writer | any of docs |

### refactoring

Phases: discovery, architecture, planning, implementation, integration, qa, bugbot, security, delivery

| Specialist | Selected when |
| --- | --- |
| product-engineer | any of unclear_requirements |
| software-architect | any of architecture_change, complex |
| database-architect | any of database |
| backend-engineer | any of backend |
| frontend-engineer | any of frontend |
| ml-engineer | any of ml |
| devops-engineer | any of deployment |
| qa-engineer | always |
| bugbot | always |
| security-engineer | any of auth, multi_tenant, sensitive_data |
| technical-writer | any of docs |

### debugging

Phases: discovery, planning, implementation, integration, qa, bugbot, security, delivery

| Specialist | Selected when |
| --- | --- |
| product-engineer | never |
| software-architect | any of architecture_change |
| database-architect | any of database |
| backend-engineer | any of backend |
| frontend-engineer | any of frontend |
| ml-engineer | any of ml |
| devops-engineer | any of deployment |
| qa-engineer | always |
| bugbot | always |
| security-engineer | any of auth, multi_tenant, sensitive_data |
| technical-writer | any of docs |

### code-review

Phases: discovery, planning, qa, bugbot, security, delivery

| Specialist | Selected when |
| --- | --- |
| product-engineer | any of unclear_requirements |
| software-architect | any of architecture_change, complex, multi_tenant |
| database-architect | any of database |
| backend-engineer | any of backend |
| frontend-engineer | any of frontend |
| ml-engineer | any of ml |
| devops-engineer | any of deployment |
| qa-engineer | always |
| bugbot | always |
| security-engineer | any of auth, multi_tenant, sensitive_data, backend, deployment |
| technical-writer | any of docs |

## Specialists

| Specialist | Task kinds | Owns documents |
| --- | --- | --- |
| product-engineer | design, review | PRD.md |
| software-architect | design, review | ARCHITECTURE.md, API_CONTRACTS.md, DECISIONS.md |
| database-architect | design, implement, verify, review | DATABASE_SCHEMA.md |
| backend-engineer | design, implement, verify, review | - |
| frontend-engineer | design, implement, verify, review | - |
| ml-engineer | design, implement, verify, review | - |
| devops-engineer | design, implement, verify, review | - |
| qa-engineer | design, implement, verify, review | TEST_REPORT.md |
| bugbot | review | BUG_REVIEW.md |
| security-engineer | design, review | SECURITY_REVIEW.md |
| technical-writer | docs, review | - |

When the owner of a required document is not selected, the orchestrator produces it. A task gets at most 3 attempts.

## Budgets

| Budget | Subagent launches | Parallel tasks | Rework rounds | Approach |
| --- | --- | --- | --- | --- |
| economy | 0 | 1 | 1 | One agent does everything inline and writes a single short document. |
| balanced (default) | 4 | 2 | 1 | A few subagents for the work that benefits most; short documents. |
| full | 12 | 3 | 2 | Broad delegation and complete documentation. |

## Modes

- `planning`: phases discovery, architecture, planning, delivery. Extra approvals: none.
- `supervised`: phases discovery, architecture, planning, implementation, integration, qa, bugbot, security, delivery. Extra approvals: major-architecture, start-implementation, sensitive.
- `autonomous`: phases discovery, architecture, planning, implementation, integration, qa, bugbot, security, delivery. Extra approvals: none.

## Approvals

Mandatory in every mode:

- `destructive`: Destructive operations such as deleting data, files you did not create, or rewriting shared history.
- `production-deploy`: Deploying or releasing to production.
- `irreversible-db`: Irreversible database changes.
- `secrets`: Creating, changing or rotating secrets.
- `external-infra`: Changing external infrastructure or third-party services.
- `out-of-scope`: Significant scope or architecture changes outside the approved boundaries.

Additional in supervised mode:

- `major-architecture`: Major architectural decisions, before the architecture gate closes.
- `start-implementation`: Approval of the implementation plan, before the planning gate closes.
- `sensitive`: Sensitive operations such as auth logic, payments, or adding a major dependency.
