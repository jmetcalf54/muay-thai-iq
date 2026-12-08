# Architecture

## Status

This document records approved direction and proposed implementation details. Milestone 1 implements only the FastAPI foundation; persistence and business features remain planned. Major changes require user approval; pending details must be resolved at the relevant milestone.

## Implemented backend foundation

`backend/app/main.py` exposes `create_app()`, which validates Pydantic Settings before constructing FastAPI. Shared configuration lives in `app/core/config.py`; the process-health router and response schema live in `app/health/`. Mounting the router at `/api` gives `GET /api/health` with exactly `{"status":"ok"}`. `/health` is not exposed. Database readiness remains milestone 2 work.

The backend uses CPython 3.14.4, uv, a backend-local `.venv`, `pyproject.toml`, and a tracked `uv.lock`. Runtime dependencies and the development dependency group are separate; interpreter downloads are disabled. Pytest exercises settings and in-process HTTP, Ruff handles formatting/linting, and strict mypy checks application and test code. README contains setup commands; the roadmap records verification evidence.

## Approved decisions

- Feature-based modular monolith using Python, FastAPI, and Pydantic.
- PostgreSQL with synchronous SQLAlchemy and Alembic.
- React and TypeScript with Vite.
- OpenAI behind an isolated client interface.
- Pytest, Vitest, and React Testing Library.
- Database-backed cookie authentication in milestone 6.
- Docker and GitHub Actions when appropriate.
- Individual AI-generated training sessions first; weekly planning later.

## Boundaries and request flow

```text
React UI -> FastAPI router -> feature service -> SQLAlchemy -> PostgreSQL
                                  |
                         plans client interface
                                  |
                       mock client / OpenAI client
```

Use one backend deployment and one relational database. Feature modules own their business behavior and data access. Routers translate HTTP requests and responses; services enforce business rules and transaction boundaries; Pydantic schemas define external contracts. ORM models remain separate from API schemas to avoid accidental field exposure.

Proposed modules are `combinations`, `training`, `analytics`, `accounts`, and `plans`. Shared code should be limited to configuration, database lifecycle, security, errors, and logging. Analytics reads persisted training data; it does not ask the AI to calculate totals. Plans may use account preferences, library entries, and training summaries through explicit interfaces. Avoid circular imports and services that depend on HTTP handlers.

Start with direct SQLAlchemy queries in feature services where clear. Add repository classes only when concrete duplication or query complexity justifies them. Do not create a generic repository framework.

## Proposed repository layout

Paths below describe the broader future structure. Currently only `app/main.py`, `app/core/`, `app/health/`, tests, and backend dependency configuration exist. Database, business-module, frontend, evaluation, and deployment paths are deferred.

```text
backend/
  app/
    main.py
    core/                  # Settings, security, errors, logging
    db/                    # Engine, sessions, ORM registration
    modules/
      combinations/
      training/
      analytics/
      accounts/
      plans/               # Generation, validation, client boundary, prompts
  migrations/
  tests/unit/
  tests/integration/
  evals/
  pyproject.toml
frontend/
  src/app/                 # Routes and providers
  src/features/
  src/components/
  src/lib/
  package.json
docs/
.github/workflows/         # Introduced when CI is useful
compose.yaml               # Introduced with local service tooling
```

A feature can begin with `router.py`, `schemas.py`, `models.py`, and `service.py`, creating only files that have a purpose. Frontend routing and server-state library remain pending. Python package tooling is uv; resolved backend versions are recorded in `backend/uv.lock`.

## Data and transactions

Proposed entities:

- Combination and its ordered technique steps, difficulty, equipment, and tags.
- Training session and practiced-combination links, including date, duration, type, optional rounds, effort, and notes.
- User, training profile, and authentication session from milestone 6.
- Generation attempt and generated training session from milestones 8–9; accepted drafts may link to completed journal entries.

Use relational columns and constraints for identity, ownership, dates, relationships, and frequently queried fields. A validated JSONB snapshot may hold generated prescriptions and input summaries; do not put the entire application model into JSON. Final columns and snapshot retention are pending design review at each milestone.

Create a SQLAlchemy session per request or explicit unit of work; never share it across concurrent requests. Services control commit/rollback for a complete operation. Database constraints reinforce schema validation. Review every Alembic migration, including data-loss implications; run migrations explicitly rather than creating tables implicitly at application startup.

Compute analytics from journal entries initially. Count only completed recorded work, not generated suggestions. Avoid caches, materialized views, or duplicated counters until measurement demonstrates a need.

## Authentication sequencing

Milestones 1–5 are local development only and use synthetic, disposable data. Do not bind these builds for public access or represent their journal records as private accounts.

In milestone 6, add ownership columns, account/session tables, and server-side authorization to all private paths. Define a migration strategy for existing development records: assigning them to a documented development account or explicitly discarding disposable records requires a documented decision. Do not silently assign records to the next person who signs in.

Use an opaque, high-entropy session token in an HttpOnly cookie and store a one-way token digest with expiration/revocation information in PostgreSQL. Use secure cookie transport in deployed environments, appropriate SameSite behavior, CSRF protection for mutations, password hashing, and authentication rate limits. Exact policies and supporting libraries remain pending. Do not store authentication tokens in browser local storage.

Prefer a common origin for the deployed frontend and `/api`; use Vite proxying during local development where practical. This reduces cross-origin cookie configuration. Deployment routing remains a hosting decision.

## AI boundary and lifecycle

The plans service depends on a narrow client interface that accepts bounded generation context and returns typed candidate content or a defined failure. Provider-specific request/response formats stay inside the OpenAI adapter. Mock implementations exercise the same contract before live integration.

1. Validate the requested single-session preferences and authorization.
2. Build a bounded summary and select eligible curated combinations. Exclude private account identifiers and notes.
3. Check/reserve quota and persist a generation attempt using a short transaction.
4. Call the client outside any open database transaction.
5. Validate response structure and business rules, including library references, equipment, and timing.
6. Save a valid draft and provenance or record a failure. Do not make invalid output available as an accepted session.
7. Require review before acceptance. Record actual completion through the journal with a unique completion link.

Proposed attempt states are pending, succeeded, and failed; draft/accepted are separate generated-session states. Define timeout cleanup and duplicate-request semantics before live calls so a crashed request cannot stay pending indefinitely or charge repeatedly without control.

Record model identifier, prompt/schema version, bounded input snapshot, validation outcome, latency, and provider usage when available. Store only what is necessary under the approved retention policy. Preserve saved sessions instead of silently regenerating them after a model change.

Start with a bounded request-response flow and no worker queue. Provider outages must not affect ordinary journaling. Retry only transient failures, with a strict bound; provider idempotency support must be verified before relying on it. Introduce background processing only if measured latency or deployment constraints justify an approved architectural change.

## Trade-offs

| Choice | Benefit | Cost or limitation |
| --- | --- | --- |
| Modular monolith | Simple local debugging, deployment, and transactions | Boundaries need discipline as modules grow |
| Synchronous persistence | Easier transaction reasoning and familiar debugging | Blocking work consumes worker capacity; measure before changing concurrency design |
| PostgreSQL throughout | Consistent constraints and query behavior in development and tests | Requires a local/test database service |
| Authentication after journal/analytics | Lets core domain behavior be learned first | Requires deliberate ownership migration and strictly local early milestones |
| Vite frontend | Clear separation from the API and straightforward client rendering | Routing, fetching, and deployment behavior must be selected explicitly |
| Database sessions | Revocation without a separate session service | Database lookup and session cleanup are required |
| Curated combinations | Traceable references and testable AI constraints | Content review and licensing work; schema checks do not establish training quality |
| Request-response generation | Fewer infrastructure concepts | Timeouts and interrupted attempts need explicit handling |

## Verification and operations

Use unit tests for pure business rules and PostgreSQL integration tests for routes, constraints, transactions, migrations, and ownership. Use Vitest/React Testing Library for meaningful UI interactions. Define browser-level release smoke checks later; an additional browser-test dependency is not assumed approved here.

Ordinary tests use mocked AI responses. Live evaluations are an explicit separate command with budget limits, representative cases, human content review, and recorded model/prompt versions. Do not assert exact prose as the definition of AI correctness.

Add linting, type checks, tests, migration checks, and build checks to GitHub Actions as their tooling exists. Keep secrets out of logs and source; do not expose paid API credentials to untrusted pull requests. Introduce Docker for reproducible services when database work begins and complete release packaging later. Hosting, recovery targets, and monitoring providers remain pending.
