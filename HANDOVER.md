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

## Async and Sarvam integration increment

FastAPI now owns an async SQLAlchemy engine, async session factory and shared async HTTP client through lifespan. The database dependency yields a request-scoped AsyncSession. Alembic retains its standalone synchronous engine. The db:event_loop factory selects SelectorEventLoop on Windows for Psycopg compatibility. Start from backend with uv run python main.py or uv run uvicorn main:app --reload --loop db:event_loop.

Added app/providers/sarvam.py using AsyncSarvamAI and scripts/smoke_sarvam.py as an explicit paid smoke check. SARVAM_API_KEY is read at runtime. Defaults are sarvam-105b, saaras:v4 and bulbul:v3. Structured output still requires application-level Pydantic validation.

Live results passed: seven-day delay extraction from Hinglish, short synthetic Hindi WAV synthesis and transcription retaining the delay. Audio stayed in memory. One chat request returned HTTP 400 because reasoning_effort none was unsupported; changed to low and retried only chat successfully. No tool execution or real microphone quality claim is established.

All 18 unit tests passed. Additional manual integration checks verified two concurrent sessions against preksha_test, ORM insert/rollback, lifespan cleanup and OpenAPI access. Alembic remains at 593ec3eb4c8d and check reports no schema differences.

Next shared backend discussion: define the cash-flow retrieval contract, anticipated-event storage and initial simulation endpoint. Agree on the implementation split before building repositories and AI orchestration.

## Frontend Rsbuild migration & UI screens increment

Migrated `frontend/` from Next.js to **Rsbuild** (React 19 + TypeScript 5.8) with **MUI v7**, **Redux Toolkit**, and **React Router v7**. Copied the synthetic persona portraits (`ananya.png`, `ramesh.png`) from Stitch into `frontend/public/images/`.

Implemented the Mauve & Ink editorial theme (`src/theme.ts`), Redux store (`app`, `conversation`, `simulation` slices), responsive `AppShell` (top pill nav, language selector, persona switcher, mobile bottom nav), custom SVG charts (`src/components/charts/ProjectionChart.tsx`), and all four routes covering the five desktop Stitch designs:

- `/` — Home overview (Ananya & Ramesh)
- `/ask` — Ask Preksha conversation + active scenario panel
- `/explore` — Look Ahead (salaried career break), Look Ahead (Ramesh irregular-income funding gap with 20th/27th delay toggle), and Look Back (interactive food-delivery reduction slider)
- `/profile` — Synthetic persona details, ordered language preferences, and AI privacy disclosure

Data is currently static synthetic demo data in `src/data/personas.ts` — backend API wiring and live Sarvam voice/chat integration remain pending. Rsbuild dev server proxies `/api` to `http://127.0.0.1:8000`.

Verification: `npm --prefix frontend run typecheck` passed with zero errors, and `npm --prefix frontend run build` built cleanly in 0.62s (178.3 kB gzipped). Visual browser review of the running UI and backend API wiring are still unverified.

