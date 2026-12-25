# Preksha

Financial foresight, in your language.

Preksha is a conversational financial decision simulator for Indian consumers across salaried, freelance, gig, self-employed and household income profiles. Users explore future decisions and replay past spending choices using their financial context, with visible assumptions and deterministic calculations.

The five-day Sarvam AI hackathon demo targets the Save More Money track. It will demonstrate two synthetic personas through the same engine and multilingual interface.

| Persona | Demo exploration |
| --- | --- |
| Salaried professional | Career breaks, lifestyle changes and alternative spending |
| Self-employed worker | Delayed customer payments, EMIs, school fees and funding gaps |

Historical replay compares observed cash flows with hypothetical changes. Future projections compare an anticipated baseline with a changed scenario. Conversation follow-ups refine assumptions while preserving the rest of the scenario.

## Current implementation

- PostgreSQL 16 in Docker Compose, with development and test databases.
- SQLAlchemy models for users, accounts, dated balances, ledger entries, chats and messages.
- Alembic migrations, including user contact and ordered language preferences.
- A pure daily, single-account simulation service and validated Pydantic contracts.
- Baseline/scenario comparison, daily balances and funding-gap periods.
- Tests exercising both income profiles, historical purchase removal and validation.

Next.js dependencies are installed. The conversation interface, database-to-simulation adapter, recurrence expansion and Sarvam calls are pending.

## Local setup

Install Python 3.11+, uv, Node.js with npm and Docker Desktop. Run commands from the repository root unless a directory change is shown.

Create a root .env containing POSTGRES_PASSWORD with a local password of your choice. Keep the existing file if already configured. Git ignores this file. PostgreSQL initializes credentials and databases on the first start of its data volume.

Start the database.

```powershell
docker compose up -d --wait
```

Install backend dependencies and apply migrations.

```powershell
cd backend
uv sync
uv run alembic upgrade head
uv run alembic current
```

Run unit tests from backend. These simulation tests need no database or hosted model.

```powershell
uv run python -m pytest -q
```

Migrate the test database from backend when needed.

```powershell
$env:PREKSHA_DB = 'preksha_test'
uv run alembic upgrade head
Remove-Item Env:PREKSHA_DB
```

Install frontend dependencies from the repository root.

```powershell
cd frontend
npm ci
```

For pgAdmin on the host, use 127.0.0.1, port 5433, username preksha, database preksha and the password from .env. The test database is preksha_test.

## Simulation contract

The entry point is simulate in backend/app/services/cash_flow.py. SimulationInput in backend/app/schemas/simulation.py carries an account ID, historical/future mode, inclusive dates, starting available cash, dated events and event edits.

An event has a stable UUID, date, income/expense direction, positive integer paise, label and observed/anticipated source. A change references an existing event and changes its date, amount or both. Zeroing an amount omits that event's cash effect. Delaying an event beyond the selected horizon removes its effect from that horizon while retaining the applied change in the result.

Historical inputs require observed events. Future inputs require anticipated events and support up to 60 inclusive days. Historical replay can cover longer periods. Input events must belong to the selected baseline period and account. Database adapters will enforce account ownership when implemented.

Results include both daily timelines, funding gaps, the ending balance difference and applied edits. A gap records its start, last shortfall day, recovery date, duration and peak amount. Recovery is absent when the gap continues beyond the horizon.

Opening cash applies immediately before the first day. Calculations net income and expenses at end of day, so same-day income can cover that day's payments. A negative balance represents cumulative unmet funding requirements. It does not determine which specific obligations were actually paid. Gaps stop at zero or a positive balance. Calculations currently assume no interest, penalties or intraday ordering. Recurring rules must eventually expand into dated occurrences before calculation.

## Product guardrails

Use synthetic financial histories for the hackathon. Sarvam will handle structured intent interpretation, regional-language interaction and explanations. Python computes all financial values. Validate intent before execution, clarify ambiguity and preserve observed records.

Defer live bank integration, statement processing, portfolio recommendations, stock-market backtesting, external market data, automated transactions, comprehensive budgeting, on-device inference and production authentication.

We build incrementally together. Read AGENTS.md for the working agreement, TODO.md for progress and HANDOVER.md for verification and the next discussion.

## Backend layout

```text
backend/
  main.py
  db.py
  app/
    models/
    schemas/
    repositories/
    services/
    api/
    tests/
  migrations/
```

Models define database entities, schemas validate inputs and outputs, repositories hold database queries, services implement calculations, and api holds routes. The repositories package and API router are ready for the next agreed feature.

Start FastAPI from backend with uv run uvicorn main:app --reload. Interactive API documentation is available at http://127.0.0.1:8000/docs.
