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


## Scheduled cash flows and March/April fixture

Revision 21f03c4e7b0b is applied to both databases. Added PlannedCashFlow, account institution/currency metadata, cash accounts and ledger transaction details. A composite foreign key prevents cross-account settlement links. Check-constraint edits were reviewed explicitly because Alembic did not autogenerate them.

Historical calculations now label due-date events as commitment. Actual school-fee settlement is March 16, linked to the March 8 due date. The actual bank history stays nonnegative. Due-date replay shows an eight-day unmet funding requirement of 4000 INR. No overdraft or late fee is assumed.

backend/data/mvp_finances.json contains synthetic Ramesh data with bank and loan accounts, four balance snapshots, eight scheduled items and six March ledger components. UPI payments and an EMI split into principal and interest are included. April starting cash is an explicit 12000 INR assumption, independent of March closing cash of 11000 INR. The synthetic reference date is April 1, 2027.

scripts/seed_demo.py seeds 21 records atomically with stable UUIDs and a transaction-scoped advisory lock. Reruns retain matching rows; conflicting values abort the transaction. Two runs passed on preksha.

Verification: 25 tests passed with PREKSHA_DB=preksha_test, including all four MVP calculations, same-account settlement enforcement, invalid payment-channel/amount rejection and seed repeatability/conflict detection. Integration test changes roll back. Test migration upgrade/downgrade/upgrade passed. Alembic check passed on both databases. No paid calls were made.

Next shared review: inspect the dataset and schema, then agree on a user-scoped repository and general baseline-building API. Partial settlement, out-of-period settlement, scenario persistence and AI interpretation remain pending. Current acceptance tests assemble inputs from the complete known fixture.

## Read-only financial API and Home/Profile integration

Added app/repositories/financial.py, app/schemas/financial.py and app/api/financial.py. Seven GET routes expose users, one user, accounts/latest snapshots, balance history, actual transactions, scheduled flows and a basic overview. Requests are scoped to the path user; foreign account filters return 404. Dates are inclusive, pagination is bounded and settlement amounts respect optional as_of. Overview distinguishes actual spending from total cash outflow, excluding loan principal from spending while retaining its cash effect.

The frontend has a typed fetch client, shared FinancialDataProvider and loading/error/retry state. Home/Profile use stored Ramesh records, dated account balances, transactions and scheduled flows. Ramesh is now the default. Ananya has no database seed, so selecting her shows a missing-data message. The date is explicitly fixed to April 1, 2027 for this dataset. Roles/portraits remain frontend presentation metadata; scenario cards are illustrative previews. Local language selection performs no writes.

Verified 29 backend tests against preksha_test, including HTTP-to-database tests rolled back after completion. TypeScript and production build passed. Live /api requests succeeded through the Rsbuild proxy and isolated headless Edge rendered Home and Profile with stored values. No paid API calls or schema changes were made in this increment. The backend was started at 127.0.0.1:8000 for the UI verification.

Next review: confirm the GET contracts and data shown on the screens, then design the simulation baseline adapter. AI tool execution and simulation endpoints remain pending. Changes are uncommitted.

## Next-step review agreement

Localization with i18next/react-i18next and ten Indian languages plus English is recorded in TODO.md, after the first AI happy path. Adithya explicitly requests a description of each proposed increment, time for questions and approval before implementation. The proposed first increment is the scoped historical-analysis contract/service that constructs actual and commitment timelines from stored records. It awaits approval. Tool registry, conversation orchestration and UI chat integration follow in separately reviewed increments.

## First AI happy path simplified

Adithya selected a spending question such as groceries or food delivery as the first happy path. Transactions are assumed pre-tagged. The existing LedgerEntry.category can hold canonical categories; the current seed has discretionary, education and loan-related categories but lacks groceries/food_delivery. Agree on a minimal category catalogue and aggregate contract before implementation. Preserve the explicit review/questions/approval workflow. Historical funding-gap narration follows this simpler path.

## Approved spending-summary foundation

Adithya approved the category catalogue, pre-tagged fixture and scoped aggregate contract. Added app/categories.py, app/schemas/spending.py and app/services/spending.py, reusing FinancialRepository for async scoped queries. No schema migration was needed.

Categories support groceries, food_delivery, dining_out, cabs, metro, bus, fuel, medicine, medical_consultation, rent, utilities, shopping and existing expense categories. Fixed groups provide broader food, transport, health, household and commitment queries. Classification is supplied by data; no automatic tagger is introduced.

The contract returns gross spending, period refunds, net spending, transaction count, resolved categories/account scope and up to twenty evidence references. Single-statement window totals remain complete when evidence is capped. Count includes refund rows. Negative net spending is supported for refund-only periods. Explicit foreign account IDs and non-INR selected accounts are rejected; default scope selects the user's INR accounts.

backend/data/spending_finances.json is an independent Ananya fixture with 29 synthetic records, including bank/FD accounts, reconciled balance snapshots, pre-tagged purchases, refunds and a transfer. seed_demo accepts --dataset spending and retains the original default. Two seed runs passed on preksha. Ananya now appears through the existing read APIs using the email already mapped by the frontend. The original Ramesh scenario records remain intact.

Verification: all 39 tests passed with PREKSHA_DB=preksha_test, including PostgreSQL aggregation, category/group scope, cross-user isolation, date boundaries, refunds, transfer/income exclusion, empty results, evidence capping and seed repeatability. Integration records were rolled back. Alembic check found no schema drift. Development service queries verified March groceries net 1550 INR, food delivery net 1300 INR and transport net 1580 INR. No paid calls or frontend edits were made.

Next action is Adithya's review of this increment and questions. Obtain approval before adding the spending-summary tool/registry and Sarvam conversation flow.

## Dataset presentation preference

Adithya requests natural-looking records and will own a single application-wide disclaimer. Dataset values now use Ananya Rao and Ramesh Sharma, ordinary merchant/account labels and realistic payment references. Contact emails remain on reserved example.com. The underlying data remains fictional.

A guarded transactional refresh updated 50 known development records after comparing existing values with the previous/new fixture versions. IDs, dates, amounts, categories and links were preserved. Both seed selections then passed. scripts.seed_demo was renamed to scripts.seed_data, and test imports/current README commands were updated.

Repeated profile badges, account captions and footer data markers were removed. The frontend profile email lookup now matches the revised records. No AI calls were made.
