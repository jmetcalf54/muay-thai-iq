# Requirements

## Status and scope

The functional requirements below remain planned. Milestones 1 and 2 implement and verify backend tooling, process health, configuration, HTTP conventions, and the PostgreSQL persistence foundation; they do not deliver the business features below. Acceptance criteria and verification evidence are recorded in the roadmap.

Muay Thai IQ serves beginner and intermediate adult recreational practitioners. Its purpose is an AI-powered training journal and personalized planner. Initial AI output is one individual training session; weekly planning is deferred.

## Functional requirements

| ID | Requirement | Milestone |
| --- | --- | --- |
| FR-01 | Browse and retrieve curated combinations; filter by difficulty, techniques, and required equipment. Return clear empty and missing-record results. | 3 |
| FR-02 | Create, view, edit, and delete training logs with training date, duration, type, optional rounds, practiced combinations, self-reported effort, and optional notes. Validate ranges and referenced combinations. | 4 |
| FR-03 | List journal history with pagination and date/type filtering in a stable order. | 4 |
| FR-04 | Report weekly session count, total training minutes, and training-type distribution for a selected date range. Empty history returns zero totals. Edits and deletions affect results. | 5 |
| FR-05 | Register, sign in, sign out, and access a profile and private training history using database-backed cookie authentication. | 6 |
| FR-06 | Enforce ownership on every private read, list, update, delete, analytics, and AI-plan operation. | 6, then maintained |
| FR-07 | Store training preferences: experience level, goals, equipment, and preferred session duration. Define accepted values before implementation. | 6 |
| FR-08 | Provide a responsive, accessible frontend for library browsing, journal management, analytics, account access, and profile editing. | 7 |
| FR-09 | Exercise a provider-independent training-generation interface using deterministic mocked success and failure responses. No live API calls are required. | 8 |
| FR-10 | Generate one draft session from explicit preferences, available equipment, a bounded recent-training summary, and eligible curated combinations. Show an empty-history path. | 9 |
| FR-11 | Validate generated output; save valid drafts with provenance; let the user review and accept a draft. Keep completed training logs distinct from suggested sessions. | 9 |
| FR-12 | Record completion through a journal entry linked to a generated session. Prevent duplicate completion links; count only journal entries in analytics. | 9 |
| FR-13 | Handle generation refusal, invalid output, timeout, provider failure, and exhausted quota without saving an invalid usable session. | 8–10 |
| FR-14 | Before public release, provide a documented account/private-data deletion path and explain backup expiration. Export scope and self-service versus manual deletion remain pending. | 11 |

Combination content is curated and read-only for the initial release. Seed data must be repeatable and must not overwrite user journal data.

## Non-functional requirements

| ID | Requirement and verification target |
| --- | --- |
| NFR-01 Security | Secrets remain outside source control; private routes enforce server-side ownership; authentication includes secure cookie settings, CSRF protection for mutations, session expiration/revocation, password hashing, and abuse controls. Verify these with targeted tests. |
| NFR-02 Privacy | Send only necessary training context to the provider. Do not send email, credentials, account IDs, or free-text journal notes by default. Explain data sharing before generation and test payload minimization. |
| NFR-03 Reliability | Journal/history/analytics work without the AI provider. Failed generation has a visible status and leaves no valid plan. Verify using a failing mocked client. |
| NFR-04 Performance | Proposed target: non-AI API p95 below 500 ms for a documented local workload of 10 concurrent users and 10,000 synthetic journal records. Record hardware, endpoint mix, and results at release; revise only with explanation. This is a target, not an existing benchmark. |
| NFR-05 AI latency | Show a loading state and enforce a configurable generation timeout, initially proposed at 30 seconds. Explain failure and permit a bounded user retry. Final timeout depends on measured provider behavior. |
| NFR-06 Accessibility | Critical flows work by keyboard, forms have labels and associated errors, and status messages are accessible. Target WCAG 2.2 AA for implemented screens; document automated and manual findings without claiming certification. |
| NFR-07 Maintainability | Feature modules, explicit validation, lint/type checks, reviewed migrations, and behavior-focused tests. Keep ordinary tests deterministic and independent of paid provider access. |
| NFR-08 Reproducibility | A fresh checkout can follow documented setup, apply migrations, seed the library, and run relevant tests. Commit dependency lockfiles when introduced. |
| NFR-09 Observability | Record request IDs, errors, generation status, latency, token usage when available, and model/prompt/schema versions. Do not log private notes, raw prompts, cookies, or secrets by default. |
| NFR-10 Recoverability | Before public release, document backups and demonstrate a restore with synthetic data. Recovery objectives and backup retention remain pending hosting decisions. |
| NFR-11 Time correctness | Preserve training dates as intended by the user; store audit timestamps in UTC. Define timezone, week-start, and date-filter semantics before analytics implementation and test boundaries. |

## AI validation, safety, privacy, and cost

- Use Pydantic schemas and provider-supported structured output, then deterministic business validation. A structurally valid response can still be unsuitable.
- Reject unknown combination IDs, unavailable equipment, invalid durations, unsupported difficulty, and inconsistent time totals. Define duration limits, effort bounds, and any tolerance before milestone 9.
- Keep warm-up, main drills, rest, and cool-down explicit in the proposed session schema. Do not invent medical or sport-science thresholds; obtain review for training content and bounds.
- Show generated content as a suggestion requiring review. Do not infer skill improvement or medical readiness from logged volume or effort.
- Exclude injury diagnosis, rehabilitation, weight-cutting, and automated clearance for sparring. Instructions involving pain or injury need a defined conservative response policy before live generation.
- Treat user text as untrusted data. Initially omit free-text notes from prompts and restrict the model to eligible library references. Do not let generated content execute commands or invoke tools.
- Keep provider calls on the server. Explain provider processing and retention separately from application storage. Do not promise zero provider retention without verified account and endpoint settings.
- Bound input history, output size, timeout, and retries. Reserve/check quota before dispatch, prevent duplicate submissions, and account for failed attempts that may still incur provider costs.
- Enforce per-user and global generation limits before public access. Exact model, limits, prices, budget, and cost-estimation method are pending approval and measurement.
- Evaluate representative beginner/intermediate cases, sparse history, equipment constraints, malformed output, refusals, and outages. Separate deterministic validation results from subjective content review.

## Out of initial scope

Weekly planning, autonomous adaptation, video/technique analysis, live coaching chat, wearables, coach accounts, social features, leaderboards, payments, native mobile apps, offline synchronization, and user-authored combination publishing.

## Pending decisions

- Profile enums, journal types, effort scale, field limits, pagination limits, and duplicate-completion rules.
- Timezone preference, week start, date-range inclusivity, and handling of future training dates.
- Combination source, content license, and qualified reviewer for training content and evaluation rubrics.
- Password policy, session lifetime, email verification/recovery flow, and registration abuse controls. Resolve before public registration.
- AI model, approved budget, quota values, timeout/retry policy, generation consent wording, and provider-retention review.
- Generated-session schema, training bounds, manual editing scope, and provenance retention period.
- Hosting, domain, deployment budget, public versus invitation-only access, backup policy, deletion process, and export scope.

These are decision checkpoints, not authorization to expand the architecture or implement future milestones.
