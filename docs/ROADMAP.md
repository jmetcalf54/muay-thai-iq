# Roadmap

## Status and completion rules

Milestone 0 delivers this documentation baseline. Milestones 1–11 are planned and have not been implemented or tested. Each milestone requires an implementation summary, actual check results, and updated documentation before it is marked complete. Acceptance criteria are future gates, not claims of current behavior.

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
- A health endpoint responds successfully without a database or AI provider.
- Pytest verifies the health response, a representative validation error, and configuration failure for required invalid settings.
- Formatting/linting and relevant type checks run successfully; record exact tool choices and versions.
- No credentials are required for health checks or ordinary tests.

## 2. Database foundation

Scope: PostgreSQL configuration, synchronous SQLAlchemy lifecycle, Alembic, and isolated integration-test setup. Docker Compose may be introduced here for PostgreSQL.

Acceptance criteria:

- Documented setup creates a usable development database through migrations, not implicit startup table creation.
- Migrations apply from an empty PostgreSQL database; any reversible migration is tested on disposable data.
- Integration tests demonstrate persistence and rollback on failure without touching development data.
- Database unavailability produces an observable failure; process health and database readiness have distinct meanings.
- Generated migration operations are reviewed and database credentials remain external to source control.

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
