# Muay Thai IQ

Muay Thai IQ is a planned AI-powered training journal and personalized training planner for beginner and intermediate adult recreational Muay Thai practitioners.

The initial AI feature will generate individual training sessions. Weekly planning is deferred.

## Current status

Milestone 0: project planning and documentation. This repository currently contains documentation and Git ignore rules only. No application features, dependencies, database, authentication, frontend, AI integration, or deployment have been implemented or verified.

There are no installation or run commands yet. Add tested instructions as the corresponding milestones are implemented.

## Planned capabilities

- Browse a curated Muay Thai combination library.
- Record, edit, and review training sessions.
- Track recorded training activity and consistency.
- Maintain a private account and training history.
- Generate an individual training session using preferences, available equipment, and recent training history.

Generated sessions will require user review. The application is intended for supplementary recreational training; it will not assess technique, diagnose injuries, prescribe rehabilitation, or provide weight-cutting advice.

## Approved technical direction

| Area | Decision |
| --- | --- |
| Backend | Python, FastAPI, Pydantic |
| Persistence | PostgreSQL, synchronous SQLAlchemy, Alembic |
| Frontend | React, TypeScript, Vite |
| AI | OpenAI API behind an isolated client interface |
| Testing | Pytest, Vitest, React Testing Library |
| Architecture | Feature-based modular monolith |
| Authentication | Database-backed cookie authentication in milestone 6 |
| Tooling | Docker and GitHub Actions when appropriate |

## Development sequence

0. Project planning and documentation
1. Backend foundation
2. Database foundation
3. Combination library
4. Training journal
5. Training analytics
6. Authentication
7. Frontend
8. AI foundation with mocked responses
9. AI training planner
10. AI evaluations and reliability
11. Portfolio release

Milestones 1–11 are planned. Work before authentication must remain local development with synthetic data; private multi-user access must be verified before public exposure.

## Project documentation

- [Requirements](docs/REQUIREMENTS.md): functional requirements, quality targets, AI constraints, and pending product decisions.
- [Architecture](docs/ARCHITECTURE.md): module boundaries, data flow, trade-offs, and security design.
- [Roadmap](docs/ROADMAP.md): milestone scope and measurable acceptance criteria.
- [Agent instructions](AGENTS.md): rules for scoped, explainable, tested contributions.

This is an educational portfolio project. Changes should be small enough to understand, review, test, and maintain independently. Do not treat planned behavior or acceptance criteria as evidence that the application already works.
