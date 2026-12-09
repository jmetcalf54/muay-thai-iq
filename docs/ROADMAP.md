# Roadmap

## Status and completion rules

Milestone 0 delivers the documentation baseline. Milestones 1 and 2 are complete with the local evidence below; milestones 3–11 remain planned. Each milestone requires an implementation summary, actual check results, and updated documentation before it is marked complete. Future acceptance criteria are gates, not claims of current behavior.

Follow the sequence below. Limit each change to the requested milestone; document dependencies rather than implementing later features prematurely. Resolve blocking pending decisions in REQUIREMENTS.md at the relevant milestone.

## 0. Project planning and documentation

Scope: README, agent instructions, ignore rules, requirements, architecture, and this roadmap.

Acceptance criteria:

- Exactly the six approved files are created; no application code, environment, database, or dependency setup is introduced.
- Documentation consistently identifies individual-session generation as the initial AI feature and weekly planning as deferred.
- Approved stack, all 12 milestones, measurable completion gates, AI constraints, and pending decisions are documented.
- Workspace status and document consistency are inspected; application tests are reported as not applicable at this stage.

## 1. Backend foundation

Scope: minimal FastAPI application, settings, request/response conventions, and backend test setup. No database required.

Acceptance criteria:

- Documented commands start the API from a fresh environment.
- `GET /api/health` returns HTTP 200 and exactly `{"status":"ok"}` without a database or AI provider.
- Pytest verifies the health response, a representative validation error, and configuration failure for required invalid settings.
- Formatting/linting and relevant type checks run successfully; record exact tool choices and versions.
- No credentials are required for health checks or ordinary tests.

### Milestone 1 completion evidence — 2026-12-08

Completed on Windows using CPython 3.14.4 at `C:\Python314\python.exe` and uv 0.13.13. A new backend-local `.venv` was created and synchronized from `uv.lock`. No new interpreter was downloaded. Runtime dependencies: FastAPI 0.165.2, Pydantic 2.14.4, Pydantic Settings 2.16.4, Uvicorn 0.56.0. Development dependencies: HTTPX 0.29.0, Pytest 9.2.0, Ruff 0.17.6, mypy 2.4.1. Transitive versions and package hashes are in the lockfile.

Commands executed from `backend`:

```powershell
& C:\Python314\python.exe -m uv lock --python C:\Python314\python.exe --no-python-downloads
& C:\Python314\python.exe -m uv sync --locked --python C:\Python314\python.exe --no-python-downloads
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy
```

Results: locked sync succeeded; all 8 tests passed; final formatting, lint, and strict type checks passed (11 Python source files). Tests cover health status/body/content type, OpenAPI/docs, the absence of an unprefixed health alias, valid settings overrides, safe defaults, two invalid-setting cases that prevent app creation, and standard 422 validation through a test-only route. No credentials, database, or provider are needed.

An actual subprocess ran `.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000`. A Python standard-library HTTP smoke check asserted health status/content type/exact JSON, the health path in `/openapi.json`, and Swagger HTML at `/docs`; all returned 200. Cleanup terminated the subprocess and confirmed it stopped. This checks network HTTP separately from TestClient.

Initial issues: uv was absent and was installed with the approved interpreter using `python -m pip install --user uv` (resolved 0.13.13). The first lock attempt failed because sandbox access to uv's user cache was denied; the approved retry succeeded. Ruff initially found one formatting discrepancy; `python -m ruff format .` corrected it before the final check. Pytest reports one Starlette deprecation warning recommending HTTPX2 for TestClient; the selected HTTPX client still passes. A malformed documentation patch was rejected without changing files and then corrected.

API path decision: `/api/health` replaces the earlier conversation's `/health` proposal and follows the architecture's `/api` convention. Existing committed documents had no conflicting concrete health path. Configuration failure means rejecting invalid supplied values; safe defaults do not require arbitrary mandatory environment variables.

Limitations: no separate fresh-checkout recreation, non-Windows verification, reload-mode verification, offline install, or manual browser rendering check. A newly created environment was exercised in this checkout. Later milestones remain unimplemented. The full release reproducibility target remains milestone 11 work.

## 2. Database foundation

Scope: PostgreSQL configuration, synchronous SQLAlchemy lifecycle, Alembic, and isolated integration-test setup. Docker Compose may be introduced here for PostgreSQL.

Acceptance criteria:

- Documented setup creates a usable development database through migrations, not implicit startup table creation.
- Migrations apply from an empty PostgreSQL database; any reversible migration is tested on disposable data.
- Integration tests demonstrate persistence and rollback on failure without touching development data.
- Database unavailability produces an observable failure; process health and database readiness have distinct meanings.
- Generated migration operations are reviewed and database credentials remain external to source control.

### Milestone 2 completion evidence - 2026-12-09

Implemented the approved database foundation without business models: optional masked database settings, lazy per-app engine/session factory, request-scoped synchronous sessions, explicit operation-owned transactions, connection-only readiness, reviewed empty baseline `0001`, and separate Compose development/test PostgreSQL services on localhost 5433/5434. Native PostgreSQL remained running on 5432. No startup schema creation, authentication, frontend, or AI implementation was added.

Environment: Windows AMD64 CPython 3.14.4 (GIL enabled), uv 0.13.13, Docker 29.9.2, Compose v5.6.1, image `postgres:18.7-bookworm`. Docker was reachable during implementation; both new containers became healthy. Generated different local random credentials into ignored `.env` without displaying them. Newly locked packages: SQLAlchemy 2.0.59, Psycopg/psycopg-binary 3.3.10, Alembic 1.20.1, greenlet 3.5.6, Mako 1.4.3, MarkupSafe 3.0.4, tzdata 2026.6. Existing backend versions remained unchanged.

Executed from `backend`, with credentials supplied through process environment where required:

```powershell
& C:\Python314\python.exe -m uv sync --locked --python C:\Python314\python.exe --no-python-downloads
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pytest -m postgres
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy
```

Results: locked sync succeeded; ordinary suite **27 passed, 10 deselected**; PostgreSQL suite **10 passed, 27 deselected**; formatting/lint passed; strict mypy passed across 23 Python files including migrations. Deselections are complementary marker selections, not skipped acceptance checks. Both test invocations retain the known Starlette/HTTPX TestClient warning. An initial long test SQL literal and Alembic path-separator deprecation were corrected before final verification.

Acceptance evidence:

- Development database initialized through explicit Alembic upgrade, leaving only `alembic_version` at revision `0001` in public schema.
- PostgreSQL migration test starts without the version table, upgrades, inspects schema/revision, downgrades to base, re-upgrades, checks metadata drift, and reads committed revision state through an independent connection. Reviewed baseline upgrade/downgrade contain no operations.
- Persistence test commits a flushed test-only ORM row and reads it in an independent session. Failure test flushes one insert, triggers a uniqueness violation, and proves the entire transaction rolled back. Request-dependency tests verify uncommitted writes disappear on both normal and exceptional exits and connections return to the pool.
- Integration fixtures guard host, port, dialect, database, role, and query options before connecting, then verify actual database/role identity. Tests confirm the test cluster has neither the development database nor development role. A separate before/after snapshot confirmed development schemas, public tables, and revision were unchanged by the PostgreSQL suite. Unique probe schemas are removed after tests.
- Readiness tests verify 200 with PostgreSQL; 503 when unset, unreachable, or credentials are rejected; pool-exhaustion failure and recovery; sanitized failure logging; process health remains 200 independently.
- Credentials remain external to tracked files; `.env.example` contains empty placeholders and settings mask URL values and validation inputs.

Additional verification: development CLI reports `0001 (head)` and no new upgrade operations. An actual Uvicorn subprocess returned HTTP 200 with the exact health and readiness JSON over localhost; it was then stopped. Final Compose inspection showed both project containers healthy, while native PostgreSQL still accepted connections on 5432. Git whitespace checks passed and a scan confirmed the generated local credentials were absent from tracked and reviewable untracked files. Both project database containers were left running; no native service was altered.

All Milestone 2 gates have evidence. Limitations: the baseline proves migration plumbing, not reversibility of future business DDL; readiness checks connectivity rather than revision currency; database tests require exclusive serial use of the dedicated test container; roles/pool limits are local development choices. Separate fresh-checkout and non-Windows verification remain unperformed. No commit, push, deployment, or later-milestone work occurred.

## 3. Combination library

Scope: combination model, repeatable curated seed data, retrieval, filters, and pagination where appropriate.

Acceptance criteria:

- Seed a reviewed starter set; proposed size is 20–30 combinations, with final content/count approved before seeding.
- Seeding twice does not duplicate entries or alter unrelated data.
- Tests cover retrieval, missing IDs, every supported filter, invalid filter values, empty results, and deterministic ordering.
- Each combination has ordered steps and defined difficulty/equipment metadata; document content source and licensing status.

## 4. Training journal

Scope: local-only journal CRUD, history filtering, and practiced-combination links using synthetic records.

Acceptance criteria:

- Tests create, retrieve, edit, delete, and list sessions against PostgreSQL.
- Tests cover invalid durations/effort, missing combination references, missing records, filter boundaries, and stable pagination.
- A failed write leaves no partial session or relationship records.
- Document field limits, effort scale, training-date semantics, and the temporary lack of account ownership.
- No public deployment or real private training data is introduced.

## 5. Training analytics

Scope: weekly session counts, training minutes, training-type distribution, and date-range selection.

Acceptance criteria:

- A known fixture yields exact expected totals for each metric.
- Tests cover empty history, edits, deletions, week boundaries, and date-range boundaries.
- Decide and document timezone and week-start semantics before implementation.
- Metrics describe recorded activity; no claim of inferred technique or fighting-skill improvement appears.

## 6. Authentication

Scope: accounts, training profile, database-backed cookie sessions, and ownership enforcement.

Acceptance criteria:

- Tests cover registration, duplicate registration, login success/failure, logout, expired/revoked sessions, and unauthorized access.
- Two-user tests prove isolation for every private journal and analytics read/write path, including filtered lists.
- Tests verify password hashing, token-digest storage, deployment cookie policy, mutation CSRF protection, and basic login abuse controls.
- Ownership migration handles pre-account synthetic records through a documented explicit decision.
- Profile validation covers supported goals, experience, equipment, and duration preferences.
- Decide verification/recovery and registration policy. Public registration stays disabled until the chosen release requirements are implemented and tested.

## 7. Frontend

Scope: Vite React/TypeScript UI for accounts, profile, combination library, journal, and analytics. No live AI UI is required yet.

Acceptance criteria:

- A user can sign in, record/edit/delete a session, browse combinations, and view updated metrics through the UI.
- Vitest/React Testing Library tests cover meaningful form submission, validation, loading/empty/error states, and expired-session behavior.
- Critical forms work with keyboard navigation and associated labels/error messages; verify responsive layouts at documented mobile and desktop sizes.
- Frontend build, lint, and type checks pass with actual results recorded.
- Document and run a manual browser smoke workflow; update tested setup commands.

## 8. AI foundation with mocked responses

Scope: isolated client contract, fake client, candidate schemas, validation pipeline, and generation state handling. No live provider calls.

Acceptance criteria:

- Deterministic tests cover successful generation, malformed content, refusal, timeout, and client failure.
- Payload tests demonstrate that notes, email, credentials, and account identifiers are excluded.
- Invalid candidates cannot become usable saved sessions; failure state is observable.
- Design duplicate submission, quota reservation, interrupted-attempt cleanup, and model/prompt/schema provenance before live integration.
- Backend and frontend ordinary tests run without an OpenAI API key.

## 9. AI training planner

Scope: live OpenAI adapter and UI for one-session generation, review, acceptance, and completion linking.

Acceptance criteria:

- Resolve model, budget, data-sharing notice, retention review, training bounds, quota values, and content-review ownership before live calls.
- An explicitly configured smoke run produces a reviewable session from approved test inputs; record model/prompt/schema versions and actual outcome.
- Automated tests reject unknown combinations, unavailable equipment, unsupported difficulty, invalid timing, and unauthorized access.
- Users can review a saved draft, accept it, and link one completed journal entry without double-counting analytics.
- Repeated submissions do not create uncontrolled duplicate calls; timeout/failure paths remain usable and ordinary journaling works during provider failure.
- Enforce generation quotas and bounded time/output/retries; record available usage and latency without leaking private data.

## 10. AI evaluations and reliability

Scope: representative evaluation cases, human rubric, failure analysis, and operational limits.

Acceptance criteria:

- Maintain at least 20 reviewed cases covering beginner/intermediate profiles, empty history, equipment restrictions, short sessions, conflicting input, and adversarial text.
- Separate offline mocked validation tests from explicitly invoked paid evaluations.
- Every accepted result satisfies deterministic constraints; refusals, invalid results, and timeouts are counted separately rather than hidden.
- Agree on human-review scoring and release thresholds before running the scored evaluation. Record raw counts, denominators, versions, reviewer findings, latency, and cost where available.
- Demonstrate quota exhaustion, bounded retries, provider outage, interrupted-attempt cleanup, and duplicate-submission behavior.
- Document unresolved failures and release-blocking issues; do not label the planner safe merely because automated checks pass.

## 11. Portfolio release

Scope: release packaging, CI, approved hosting, documentation, privacy controls, and presentation. Publishing requires authorization.

Acceptance criteria:

- A fresh checkout follows tested setup instructions, applies migrations, loads synthetic demo data, runs checks, and builds the frontend.
- GitHub Actions runs relevant backend/frontend checks with PostgreSQL integration and no paid model calls or exposed secrets.
- Complete container packaging where useful and document environment variables without real values.
- Run a documented end-to-end browser smoke check for account access, logging, analytics, generation review, and completion.
- Record performance results against the requirements workload, accessibility findings, and known limitations; resolve or explicitly agree on unmet release targets.
- Confirm approved registration/recovery policy, account deletion process, provider disclosure, generation budget controls, and private-data access tests.
- Demonstrate backup restoration with synthetic data and document backup/deletion retention under the selected host.
- Provide a portfolio walkthrough explaining architecture, AI constraints/evaluation results, testing evidence, and trade-offs. Clearly label all deferred features.

## Evidence to report for each implementation milestone

Report changed behavior and files, important design decisions, exact checks executed and actual outcomes, checks not run and why, remaining limitations, and whether each milestone gate was met. Do not automatically commit, push, or deploy.
