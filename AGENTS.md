# Development instructions

These instructions apply throughout this repository. Follow explicit user instructions and keep the educational purpose of Muay Thai IQ central to the work.

## Before changing files

- Inspect repository status and relevant existing files before modifying code. Read the README and relevant requirements, architecture, roadmap, implementation, and tests.
- Identify the requested milestone and its acceptance criteria. Keep changes scoped to that milestone and the user's request.
- Clearly distinguish implemented behavior, verified behavior, assumptions, and planned work. If the documents conflict or a necessary decision is pending, explain the issue and request clarification when it blocks the task.
- Do not implement later milestones merely because their design is documented.

## Architecture and scope

- Follow the approved feature-based modular monolith: Python, FastAPI, Pydantic, PostgreSQL, synchronous SQLAlchemy, and Alembic; React, TypeScript, and Vite; OpenAI behind an isolated client interface.
- Use Pytest for backend tests and Vitest with React Testing Library for frontend tests. Introduce Docker and GitHub Actions when justified by the milestone.
- Implement database-backed cookie authentication in milestone 6. Do not expose pre-authentication journal data publicly or use real private data in early development.
- Keep HTTP handling, business rules, database operations, and provider integration understandable and separated where useful.
- Avoid unnecessary abstractions and dependencies. Do not add microservices, queues, vector databases, generalized agent frameworks, or unrelated infrastructure without an actual requirement.
- Request approval before major architectural changes. Examples include changing the stack, replacing synchronous persistence, changing the authentication model, introducing a new service, or expanding the initial AI feature to weekly planning.
- Resolve routine implementation details within the approved architecture using judgment; explain important implementation and architectural decisions and their trade-offs.

## Security and AI

- Never hardcode or commit secrets. Use environment-based configuration, sanitized examples, and ignore rules. Do not print credentials or include them in tests, logs, screenshots, or fixtures.
- Enforce ownership on private resources once accounts are introduced. Client-side hiding is not authorization.
- Treat AI output as untrusted. Validate structure and business rules before saving a usable generated session.
- Minimize data sent to the AI provider. Do not send credentials, account identifiers, or free-text journal notes by default.
- Do not claim that schema validation certifies training safety or quality.
- Keep paid provider calls out of ordinary test runs. Live calls require configured credentials and the approved budget and privacy decisions.

## Testing and reporting

- Add appropriate tests when implementing features. Test meaningful behavior, failure cases, ownership boundaries, and business rules rather than mirroring implementation details.
- Run relevant tests and report their actual results, including commands, failures, skipped checks, and environment limitations.
- Never claim that unexecuted tests passed. Distinguish static inspection from runtime verification.
- Review generated migrations and test relevant database behavior against PostgreSQL.
- Update documentation when implemented behavior, setup steps, decisions, or milestone status change. Mark a milestone complete only when its acceptance criteria have evidence.

## Collaboration and education

- Explain what changed, why it changed, how it was verified, and any remaining limitations in plain language.
- Explain unfamiliar concepts and important code paths so the user can understand and maintain them independently. Prefer small, reviewable changes over opaque generated scaffolding.
- Do not automatically commit or push changes. Do not deploy or publish without authorization.
- Respect task-specific file restrictions. Do not install dependencies, configure services, create environments, or expand scope unless authorized by the current task.
