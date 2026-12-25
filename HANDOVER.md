# Preksha handover

## Product and collaboration

Preksha serves regular and irregular income profiles through a shared financial simulation engine. The hackathon demonstrates a salaried professional and a self-employed worker. Historical replay and future simulations support regional-language conversational exploration. AGENTS.md preserves the working agreement. TODO.md tracks the remaining work.

## Foundation

The backend uses uv, FastAPI, SQLAlchemy, Alembic, Psycopg and Pydantic. The frontend has Next.js/React/TypeScript dependencies. PostgreSQL 16 runs through Compose on 127.0.0.1:5433 with databases preksha and preksha_test. The ignored root .env holds the password.

Six tables and user-schema revision 593ec3eb4c8d were applied to both databases. Prior verification covered migration rollback on the test database, ORM/schema alignment and rolled-back user constraint checks. These were manual checks. This increment changes no database schema.

## Current increment

Added validated contracts in backend/app/schemas/simulation.py and a pure service in backend/app/services/cash_flow.py. One selected account supplies observed events for historical mode or anticipated events for future mode. The service applies date/amount edits separately and returns daily baseline/scenario balances and funding gaps.

Assumptions are inclusive dates, end-of-day netting, a nonnegative opening available balance immediately before the first day, integer paise, and no interest or penalties. Negative results track cumulative unmet funding. Recovery occurs at zero or above. The first language remains the user's default preference.

Verification completed with uv run python -m pytest -q from backend. All 13 tests passed, covering both income profiles, historical spending removal, unmodified inputs, gap recovery, unresolved gaps, same-day netting, empty events and invalid requests. No paid calls were made.

## Next review and ownership

Adithya and the agent review this contract before further implementation. Discuss recurrence expansion, month-end handling and reconciliation of anticipated events with actual payments. Suggested split is Adithya implementing recurrence expansion and the agent writing fixtures/tests once the interface is agreed.

Database mapping, recurring schedules, simulation persistence, conversational follow-ups, Sarvam integration, Next.js pages are pending. A concrete delayed-payment fixture is tested, while realistic complete persona histories still need seeding. Changes remain uncommitted.

Backend structure follows the requested packages under backend/app: models, schemas, repositories, api and services, with db.py and main.py at backend root. ORM entities are grouped by domain modules and Alembic imports models metadata. Repositories has no query implementations yet and api exports an empty router. Verified 13 passing tests, FastAPI OpenAPI access and Alembic current/check after restructuring. The FastAPI client smoke check emitted an HTTPX deprecation warning from Starlette. No dependency changes were made for that warning.
