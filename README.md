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
- Async SQLAlchemy sessions managed by the FastAPI lifespan.
- SQLAlchemy models for users, accounts, dated balances, ledger entries, chats and messages.
- Alembic migrations, including user contact and ordered language preferences.
- A pure daily, single-account simulation service and validated Pydantic contracts.
- Baseline/scenario comparison, daily balances and funding-gap periods.
- Tests exercising both income profiles, historical purchase removal and validation.

Next.js dependencies are installed. The conversation interface, database-to-simulation adapter, recurrence expansion and AI tool orchestration are pending. Async Sarvam chat, synthesis and transcription adapters have passed small live checks.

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

Start FastAPI from backend with uv run uvicorn main:app --reload --loop db:event_loop. Interactive API documentation is available at http://127.0.0.1:8000/docs.

## Sarvam integration

The current model defaults are sarvam-105b for chat, saaras:v4 for transcription and bulbul:v3 for speech output. Gateway constructor arguments can override the model identifiers. Set SARVAM_API_KEY in the root .env or process environment. Database and provider clients are created during FastAPI lifespan and closed on shutdown. An absent Sarvam key leaves the gateway unavailable while allowing database-only work.

The explicit live check makes paid calls using synthetic content. It extracts a seven-day delay from a Hinglish sentence, generates a short Hindi WAV with Bulbul and uploads it to Saaras. Audio remains in memory. This verifies connectivity and a synthetic round trip. Human microphone recognition and model tool execution still need testing.

From backend run the following only when you intend to use the hosted APIs.

```powershell
uv run python -m scripts.smoke_sarvam
```

For a chat-only check use uv run python -m scripts.smoke_sarvam --chat-only. The ordinary pytest suite mocks the provider and makes no live calls.

The checked endpoint accepts reasoning_effort low, medium or high. The gateway uses low. The first chat attempt with none returned HTTP 400 and was corrected.

On Windows, async Psycopg requires a Selector event loop. The db:event_loop factory handles this. Starting with uv run python main.py also selects that factory. Alembic runs synchronously through its own engine and uses the same database URL configuration.

## Synthetic March/April dataset

backend/data/mvp_finances.json contains fictional Indian accounts, UPI transactions, EMI principal/interest components, scheduled flows and settlements. March school fees are due on the 8th and paid on the 16th. Commitment replay measures cash needed to pay on time. Actual bank history uses settlement dates.

April starting cash is an explicit 12000 INR assumption, independent of March closing cash of 11000 INR. The synthetic reference date is April 1, 2027. All amounts are integer paise. No overdraft or late fee is assumed.

From backend, migrate and seed development.

```powershell
uv run alembic upgrade head
uv run python -m scripts.seed_data
```

The seed uses one transaction and a concurrency lock. Matching rows are retained on reruns. Conflicting fixture values abort the operation.

To include PostgreSQL integration tests, explicitly select and migrate the test database.

```powershell
$env:PREKSHA_DB = 'preksha_test'
uv run alembic upgrade head
uv run python -m pytest -q
Remove-Item Env:PREKSHA_DB
```

Integration test records are rolled back. Normal unit tests run without PostgreSQL. General database-to-engine mapping and the first API endpoint remain pending.

## Read-only financial APIs

The local backend exposes these GET endpoints under /api. The user ID comes from GET /api/users.

| Path | Response |
| --- | --- |
| /api/users | Stored demo users, with limit/offset pagination |
| /api/users/{user_id} | Contact details, country and ordered language preferences |
| /api/users/{user_id}/accounts | Accounts and their latest dated balance snapshot |
| /api/users/{user_id}/accounts/{account_id}/balances | Dated balance history |
| /api/users/{user_id}/transactions | Actual ledger entries, including channel, references and settlement links |
| /api/users/{user_id}/planned-cash-flows | Scheduled income/payments, settled amounts and remaining amounts |
| /api/users/{user_id}/overview | Spendable cash, prior-month actual totals and upcoming 30-day scheduled flows |

List transaction and scheduled-flow queries accept account_id, start_date, end_date, as_of, limit and offset. Date ranges are inclusive. Limits default to 100 with a maximum of 1000. Balance history accepts the same date/pagination fields. An account must belong to the path's user or the request returns 404.

For transactions and balances, as_of excludes records after that date. For scheduled flows, start_date/end_date filter the scheduled date while as_of limits actual settlements. A late payment retains its original scheduled date. Optional as_of on accounts restricts the latest stored snapshot to that date. Without it, accounts return their latest stored snapshot.

Overview defaults to today's date and accepts an explicit as_of. It reports the previous complete calendar month's income, spending and net cash movement. Loan principal transfers affect cash movement while spending excludes transfers. Spendable cash sums INR bank/cash snapshots and is unavailable if those accounts lack usable balances. Each account response retains its snapshot date. The API does not infer unrecorded movements after a snapshot.

Home and Profile fetch these basic records through the existing frontend /api proxy. They use the dataset reference date 2027-04-01, showing March's actuals and April's schedule. Monetary values stay in paise on the API and convert to rupees for display. Ramesh is the default. Seed the optional spending dataset to populate Ananya; profiles without stored records show a missing-data state. Role labels and portraits remain frontend presentation metadata.

The existing Ask/Explore interactions remain previews. This read integration adds no model calls or simulation execution. Language selection remains local UI state.

Verification covered 29 backend tests with PREKSHA_DB=preksha_test, frontend TypeScript/build, the live proxy, and headless Edge rendering of Home and Profile.

## Pre-tagged spending-summary service

The first approved spending increment is implemented in backend/app/services/spending.py, with contracts in backend/app/schemas/spending.py and the category catalogue in backend/app/categories.py.

A request specifies a canonical category or group, inclusive start/end dates and optional account IDs. User identity is supplied separately by the caller. Default scope is the user's INR accounts. Explicit foreign/unowned accounts fail validation. Groups expand through a fixed catalogue, such as transport into cabs, metro, bus and fuel.

Only observed rows marked expense contribute. Expense debits are gross spending and expense credits are refunds received during the chosen period. Their difference is net recorded spending, which can be negative for a refund-only interval. Income and transfers are excluded regardless of category. Transaction count includes both purchase and refund rows.

The query computes full aggregate totals and returns up to twenty supporting transaction references in one SQL statement. Results indicate when evidence is truncated. Zero means no matching recorded expenses in the selected scope. Data completeness is not inferred.

Ananya's separate synthetic dataset in backend/data/spending_finances.json has preassigned categories, UPI/card purchases, refunds, salary and a bank-to-FD transfer. Opening/closing snapshots reconcile. It uses independent IDs and preserves the existing Ramesh fixture.

From backend seed this optional dataset.

```powershell
uv run python -m scripts.seed_data --dataset spending
```

Repeated seed runs preserve matching records. The default seed command still selects the original MVP dataset.

For March 2027, the verified results are groceries 1700 INR gross minus 150 INR refunds = 1550 INR net, food delivery 1400 INR gross minus 100 INR refunds = 1300 INR net, and transport 1580 INR net.

All 39 tests passed with PREKSHA_DB=preksha_test. The spending service is ready for review. The AI tool wrapper, registry and conversational endpoint are the next separately approved increment.

## Dataset presentation

The repository records remain fictional and use realistic profile, account, merchant and transaction labels. Contact emails use the reserved example.com domain. The application-wide disclaimer is maintained by Adithya. Individual data rows and repeated UI badges carry ordinary labels.

Seed either dataset with scripts.seed_data. Existing IDs, categories, dates and monetary amounts were preserved during the label refresh. March groceries and food-delivery totals remain 1550 INR and 1300 INR net.
