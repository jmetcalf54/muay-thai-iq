# Muay Thai IQ

Muay Thai IQ is a planned AI-powered training journal and personalized training planner for beginner and intermediate adult recreational Muay Thai practitioners.

The initial AI feature will generate individual training sessions. Weekly planning is deferred.

## Current status

Milestones 1 and 2 implement the backend and database foundations on Windows with CPython 3.14.4. PostgreSQL 18, synchronous SQLAlchemy 2.0, Psycopg 3, explicit Alembic migrations, isolated integration tests, process health, and database readiness are implemented. Business features, authentication, frontend, AI integration, and deployment remain planned.

## Backend setup

Prerequisites: existing CPython 3.14.4 and uv. Substitute your interpreter path if different. Interpreter downloads are disabled. If uv is missing, the Windows bootstrap command used was:

```powershell
& C:\Python314\python.exe -m pip install --user uv==0.13.13
```

From the repository root:

```powershell
Set-Location backend
& C:\Python314\python.exe -m uv sync --locked --python C:\Python314\python.exe --no-python-downloads
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

uv installs locked runtime and development dependencies into `backend/.venv`. No activation is needed. Stop Uvicorn with Ctrl+C. Optional `--reload` was not verified. Keep `pyproject.toml` and `uv.lock` together in version control; uv itself is a user-level tool, not an application dependency.

In another terminal:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
Invoke-RestMethod http://127.0.0.1:8000/openapi.json
```

`GET /api/health` returns HTTP 200 with exactly `{"status":"ok"}`. It reports process health without checking external services. The `/api` prefix follows the architecture's API convention; `/health` is not an alias. OpenAPI JSON is at `/openapi.json`; interactive documentation is at `http://127.0.0.1:8000/docs`.

## Backend checks and configuration

Run from `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy
```

`create_app()` validates Pydantic Settings, creates FastAPI, and mounts the health router at `/api`. The router returns a typed `HealthResponse`, which FastAPI validates and serializes to JSON. This endpoint needs no service layer.

Settings read process environment variables; `.env` files are not loaded automatically:

| Variable | Default | Rule |
| --- | --- | --- |
| `MUAY_THAI_IQ_APP_NAME` | `Muay Thai IQ` | Nonempty string; API title |
| `MUAY_THAI_IQ_ENVIRONMENT` | `local` | `local` or `test` |
| `MUAY_THAI_IQ_DATABASE_URL` | Unset | Optional `postgresql+psycopg://user:password@host:port/database`; credentials required when supplied; query options rejected |

Invalid supplied values prevent application creation. Defaults require no configuration or credentials. Settings do not control Uvicorn's bind address; retain the explicit localhost command above.

Responses use typed JSON without a custom envelope. Standard request validation returns HTTP 422 with a `detail` list. A test-only route verifies this convention without expanding the production API. Tests isolate application environment variables and exercise the API in-process; a separate actual-server smoke check verifies localhost HTTP.

Verified on 2026-12-08: locked sync into a new `.venv`, 8 passing tests, Ruff formatting/lint, strict mypy, and an actual Uvicorn server returning 200 for health, OpenAPI JSON, and documentation HTML. The server was stopped. See [roadmap evidence](docs/ROADMAP.md) for exact versions and initial issues.

Known limitation: Starlette emits one deprecation warning recommending HTTPX2 instead of HTTPX for its test client; the current client passes all tests. A separate fresh checkout, non-Windows systems, reload mode, offline installation, and browser rendering of documentation were not tested.

## Local PostgreSQL and migrations

Docker Desktop must be running with Linux containers. Native PostgreSQL on port 5432 is left alone. Compose provides PostgreSQL `18.7-bookworm` on localhost only: development on 5433 with a named volume, and an opt-in test service on 5434 with disposable tmpfs storage. These are local development credentials/roles, not a production privilege design.

From the repository root, create `.env` only if it does not exist:

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Edit that ignored file locally and supply two different long random hexadecimal passwords. Do not commit or print the file. The implementation verification generated these values locally without displaying them. Both values are required by Compose, even when starting only development. Changing a password variable does not update a database already initialized in the development volume.

Explicitly load these simple, unquoted `KEY=VALUE` entries into the current PowerShell process and build the host application's URLs without displaying them:

```powershell
Get-Content .env | Where-Object { $_ -match '^POSTGRES_(DEV|TEST)_PASSWORD=.+' } | ForEach-Object {
    $settingName, $settingValue = $_ -split '=', 2
    [Environment]::SetEnvironmentVariable($settingName, $settingValue, 'Process')
}
$env:MUAY_THAI_IQ_DATABASE_URL = 'postgresql+psycopg://muay_thai_iq_dev:' + $env:POSTGRES_DEV_PASSWORD + '@127.0.0.1:5433/muay_thai_iq_dev'
$env:TEST_DATABASE_URL = 'postgresql+psycopg://muay_thai_iq_test:' + $env:POSTGRES_TEST_PASSWORD + '@127.0.0.1:5434/muay_thai_iq_test'
docker compose up -d --wait db
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

Compose reads root `.env` for interpolation; Python Settings never loads it automatically. Hexadecimal passwords avoid URL escaping issues. Do not run commands that dump resolved Compose configuration or environment values into shared logs.

The reviewed `0001` baseline has empty upgrade/downgrade operations. Alembic creates its revision table; no business tables exist yet. The application never runs migrations or creates tables at startup. Subsequent domain migrations belong to later milestones and require review and PostgreSQL tests. Run downgrades only against disposable data.

`GET /api/ready` returns HTTP 200 with `{"status":"ready"}` after `SELECT 1`, or HTTP 503 with `{"status":"unavailable"}` when configuration is absent or the database/pool is unavailable. It checks connectivity, not migration currency. `/api/health` retains its exact process-health contract and works without a database. Malformed supplied configuration prevents app creation; an unset URL is allowed. Readiness logs exception categories without raw connection errors or credentials.

## PostgreSQL integration checks

Keep the environment variables from the preceding setup in the same terminal. From the repository root:

```powershell
docker compose --profile test up -d --wait db-test
Set-Location backend
.\.venv\Scripts\python.exe -m pytest -m postgres
```

Ordinary `python -m pytest` excludes the `postgres` marker and needs no credentials or running database. Explicit database tests fail if `TEST_DATABASE_URL` is missing or unavailable; they never fall back to development. The test target must be exactly `127.0.0.1:5434`, database and role `muay_thai_iq_test`, using Psycopg and no URL query options. The fixture verifies the connected database/role before DDL. Run these tests serially against the dedicated test container; do not point other tools at it during a run.

Tests use independent test-only ORM metadata and unique schemas, removing them afterward. They verify real committed persistence, rollback after a flushed constraint failure, request cleanup without implicit commits, empty-database migration upgrade/downgrade/re-upgrade, schema drift, readiness, invalid credentials, and pool exhaustion/recovery. Migration tests reset only the test database's revision table and refuse unexpected public tables. No production probe table is introduced.

From the repository root, `docker compose --profile test stop` stops only this project's services and preserves the development volume. Test contents disappear when the test container stops. Do not remove the development volume unless intentionally discarding all its data.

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

Milestones 1 and 2 are complete; milestones 3–11 are planned. Work before authentication must remain local development with synthetic data; private multi-user access must be verified before public exposure.

## Project documentation

- [Requirements](docs/REQUIREMENTS.md): functional requirements, quality targets, AI constraints, and pending product decisions.
- [Architecture](docs/ARCHITECTURE.md): module boundaries, data flow, trade-offs, and security design.
- [Roadmap](docs/ROADMAP.md): milestone scope and measurable acceptance criteria.
- [Agent instructions](AGENTS.md): rules for scoped, explainable, tested contributions.

This is an educational portfolio project. Changes should be small enough to understand, review, test, and maintain independently. Do not treat planned behavior or acceptance criteria as evidence that the application already works.
