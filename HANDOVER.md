# Preksha handover

## Launch video first cut — 29 December 2026

The supplied 100-second launch script has a reviewable 1920×1080 MP4 first cut
at `launch-video/preksha-launch-first-cut.mp4`. `launch-video/render.py` creates
ten editable scene stills from current Preksha screenshots, with slow push-ins,
soft fades, lateral wipes, ivory/lavender backgrounds and editorial type inspired
by the user's reference frames. The local export was checked at exactly 100
seconds and 24 fps. It is silent: this workspace could generate Sound music and
narration, but could not materialize their WAVs into the project for mixing.
The current screenshots also predate the Highlights and tag-answer layouts;
the Look Ahead scene uses setup steps because no result recording was supplied.
Next: capture the nine live product actions in the script, add dry narration and
music WAVs to `launch-video/assets`, rerender, and review the result together.

## Tag scope in AI chat — 29 December 2026

The frontend conversation scope type includes optional tag names. Ask Preksha
and the Explore conversation panels send the latest assistant response's scope
unchanged as `previous_scope`, so a newer answer without scope does not revive
an older tag filter. Full responses already live in message and thread state;
restored history keeps the tags. Grouped result cards show read-only transaction
tag pills under the chart title when scope tags exist. Empty follow-ups produce
no row. Focused chat tag tests passed (3). Frontend typecheck still reports
existing missing MUI icon declarations; the adjacent grouped-card type error
was resolved in this increment. Browser review of a tagged answer is open.

## Capability README — 29 December 2026

README.md now describes the implemented Ask Preksha report, analysis, connected
question and scenario paths; AI-proposed Explore cards and guided Look Ahead;
and literal tag-based historical spending reports. Examples distinguish a
calculated answer from a guided future setup. The provider table reflects
Sarvam language handling and GLM-5.3 date extraction. This was a documentation
increment; no application code or tests changed. Tag search is present in the
current uncommitted code, but live behavior and the full test suite remain
unverified in this increment.

## Conversation answer highlights — 29 December 2026

Assistant answer cards now show the backend's optional highlights after the chart/table,
or after the summary when there is no result panel. The full response remains in
conversation and Explore workspace message state, so chart switches and restored
threads keep the list. Listen reads summary then highlights; the heading follows
each response's language and script style. The existing numeric text formatter is
shared with highlights. Focused frontend tests passed (4), `git diff --check`
passed. Frontend typecheck still reports pre-existing errors in `ExecutionAssets`
and several MUI icon declarations. The build was blocked while copying a locked
`dist/images/ananya.png` file. Browser review at a narrow width remains open.
Next: review an answer with and without a chart in the app.

## Home Explore suggestion loading — 29 December 2026

The Home "Scenarios to explore" card now shows compact skeleton rows while its
recommendation request is pending. `FinancialDataProvider` exposes a separate
recommendation-loading state keyed by user, date and locale, so the skeleton
does not replace the rest of the dashboard and the empty state still appears
after a failed or empty response. The frontend build passed; browser visual
review remains open.

## Optional custom tag descriptions — 29 December 2026

The custom-tag dialog now collects a required name and an optional description.
Descriptions are trimmed, limited to 500 characters and stored as nullable text
on each user's tag. The new Alembic revision is `4d58c9a1f2b7`; it is applied
to the Neon database (`neondb`). `DATABASE_URL` takes precedence over
`PREKSHA_DB`, so the earlier upgrade command with `PREKSHA_DB=preksha_test`
also targeted Neon. Alembic reports the database at the local head. The form
uses the shared transaction fields and the product's
warm, rounded dialog styling. Its helper copy explains that tag context can help
Preksha answer tag-specific questions when tag-aware search is available.

Adithya chose form and persistence only for that increment. A later uncommitted
change now adds literal tag name and comma-separated description keyword matching
for historical net-spending reports; see the capability README above. Focused
form tests passed (4) in the earlier increment. Live tag question behavior has
not yet been reviewed.

## Connected question planning — 29 December 2026

Adithya selected a combined answer before AI-generated Look Ahead cards.
`PlanningDecision` now supports an `investigate` action with up to six ordered,
validated tasks. A report task uses the existing scoped financial report tool;
a cash task reads current owned INR bank/cash balances; a runway task references
earlier monthly spending and cash tasks. The planner identifies which questions
need data and which need arithmetic. Python checks complete-month coverage and
computes average spend, estimated months of runway and any requested duration
gap using integer paise/Decimal. Period savings are displayed separately from
spendable cash. Missing or stale balances and insufficient history yield a
limited result rather than an affordability claim.

The interpreter receives all verified task facts at once and must use each
placeholder once. Ask Preksha shows multiple KPI widgets and the ordered checks.
When a runway result is available, a generated suggestion can open the guided
60-day Look Ahead form for a different expense assumption; it does not claim to
run a six-month future simulation. A follow-up correction keeps response
language and script extraction on Sarvam 105B. Historical date-scope extraction
defaults to GLM-5.3 through `SARVAM_DATE_MODEL`, independently of the planner.
Their validated fields merge into the existing turn contract. The date prompt
distinguishes a future decision date and duration from a past-ledger filter.
No live provider call was made.

Python imports and `git diff --check` passed. Frontend typecheck continues to
report only the pre-existing MUI icon declaration errors. No tests or browser
checks were run, as requested. Next: review Meera's career-break request in
the running app and inspect the planned task list, figures and combined answer.
Then replace fixed Look Ahead cards with up to two per-user AI proposals and
cap Look Back proposals at two, using the existing recommendation cache.

## Generic Explore and guided Look Ahead — 29 December 2026

Adithya chose a first future baseline built from recorded balances and remaining
planned flows, with explicit confirmation of missing income, costs and dates. The
agent owns the complete increment. Look Back now accepts every canonical expense
category and an optional exact merchant name; linked commitments remain protected.
Explore recommendations gather eligible spending in one scoped read and limit
automatic cut proposals to flexible categories, including subscriptions and travel.

Look Ahead adds a user-scoped, read-only API and a guided Explore workspace. A
selected INR bank/cash account, opening balance, remaining planned flows and
user-entered expected events form the baseline. Added events and validated date
or amount edits form the hypothetical path. The existing pure daily engine
computes both paths, funding gaps and closing differences. Recorded obligations
cannot be reduced or postponed unless their stored permissions allow it. A stale
opening balance requires a user-confirmed amount. The form exposes the source
and lists omissions; it does not infer subscription usage or missing future cash.
Future free-text questions entered under the Look Ahead filter open the guided form and do not yet receive AI-parsed
assumptions or conversational follow-ups.

Static verification: Python modules imported; `git diff --check` passed.
Frontend typecheck still fails only on the previously known missing MUI icon
declarations in other components. The frontend build stopped before compilation
because Rsbuild could not unlink a locked `dist/images/ananya.png` (EPERM).
No tests, browser checks or paid calls were run, per Adithya's request.
Next: jointly review one trip, one income-break and
one subscription-change journey in a running app, then decide the conversational
Look Ahead contract and run requested verification.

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

Final verification passed: 40 backend tests, frontend TypeScript, both renamed profiles through the live frontend proxy, headless Profile rendering, and development spending queries for groceries (155000 paise) and food delivery (130000 paise).

## v3 Stitch UI refresh (frontend only)

Updated the frontend UI to match the new `v3` Stitch designs while keeping all existing read-only FastAPI integrations (`GET /users`, `/overview`, `/accounts`, `/transactions`) via `FinancialDataProvider` and adding zero new backend APIs:

- Added `frontend/src/components/PrekshaMark.tsx` with the minimal swirl `BrandMark`, centered `PrekshaEyeIllustration`, and subtle framing `HeroDoodles`.
- Updated `frontend/src/theme.ts` with soft warm-lavender ambient gradients, lighter `Bricolage Grotesque` (`600`) and `Commissioner` (`400/500/600`) weights, and crisp `shape.borderRadius: 4` / `20px` card radii.
- Refreshed `AppShell.tsx` (minimal top-left mark, soft-lavender active nav pill with sparkle icon on Ask Preksha, compact language menu dropdown, persona pill), `HomePage.tsx` (centered editorial hero, 4 equal KPI cards, 3-column Foresight / Something to think about / Upcoming obligations bento, plus live `RecentTransactions`), `AskPrekshaPage.tsx`, and `ExplorePage.tsx` to read live balances, user names, expenses, and upcoming obligations from `useFinancialData()` with soft lavender v3 surfaces.

Verification: `npm --prefix frontend run typecheck` passed and `npm --prefix frontend run build` succeeded in 0.50s (186.0 kB gzipped). Simulation curves, Ask Preksha chat turns, and Look Back historical food-delivery replay remain illustrative frontend previews until simulation/AI endpoints are added. Visual browser check across desktop and mobile breakpoints is recommended next.

## First connected text spending happy path

Added app/schemas/conversation.py, app/tools/registry.py, app/tools/spending.py, app/services/conversation.py and app/api/conversation.py. POST /api/users/{user_id}/conversation-turns accepts text, reference_date, supported response language/style, optional account scope and up to ten history messages.

Execution is bounded to one interpretation, one validated spending_summary tool call, and one narration request. User/account scope is checked in a short session before model access, and the tool owns its separate short session. No financial records are modified. The registry keeps identity out of model-controlled arguments. Relative month boundaries are resolved in Python.

Planner outputs have separate executable and clarification shapes. Narration uses computed placeholders, validates field references, rejects literal numerical claims/format expressions and supports single/double-braced known placeholders. Stage schema names are distinct. Structured facts remain intact when narration falls back.

The frontend Ask page now calls the endpoint, stores actual replies in per-person browser-memory conversations and displays a structured spending card with gross/refund/net totals, dates, count and evidence. Removed preloaded scripted conversations from that screen. Requests are aborted on persona changes, unmount and New, and duplicate submits are disabled. New clears both conversation and result panel. Home suggestions now include the supported spending questions.

Added response-language options for ten Indian languages and English plus Hinglish style. Locale codes are passed through to the backend. Static application-text localization is still pending.

Verification: all 67 backend tests passed with PREKSHA_DB=preksha_test, including the HTTP/tool/PostgreSQL route with mocked Sarvam, cross-user rejection before model access, clarification, month boundaries, malformed actions, provider errors, registry validation and narration safeguards. Frontend TypeScript passed. Production build succeeded in a temporary directory, preserving existing tracked build artifacts.

Live Sarvam checks verified March groceries net 1550 INR. A complete live browser turn for Ananya food delivery returned 1300 INR net, 1400 INR gross, 100 INR refunds and four records with generated narration. Browser New/reset passed. An initial action echoed the user question into a clarification field, leading to stricter action variants. Narration failures and an escaped category placeholder were addressed through stage-specific schema names and renderer regression coverage. Other response languages are accepted and covered by contract tests; live output quality was checked in English in this increment.

The updated backend is running with reload at 127.0.0.1:8000 using the Windows-compatible event-loop factory. Next action is Adithya's review of this first connected path before extending tools, follow-up scope or voice.

## Conversation date-context correction

User reported that last month or named months kept showing March. Removed the UI's fixed 2027-04-01 reference from normal chat requests. ConversationRequest now defaults to the current India date. Added a typed CalendarMonthAction (month plus optional year) and deterministic Python month boundaries, including leap years and year rollover. Current explicit month/year requests override prior conversation period; omitted years resolve to the most recent occurrence.

Removed the artificial restriction that blocked an explicit recorded-data lookup beyond reference_date. The repository still reads actual recorded transactions, so empty intervals return zero rather than a different month's data. Existing fixture dates are preserved. Home/Profile retain their explicit dataset overview reference, while chat's response exposes its own reference_date.

Ask now clears the prior spending result on a new user turn, including pending/error states, avoiding stale March cards during other-month requests.

Verified 73 backend tests against preksha_test and frontend TypeScript. Added January/February/March/May HTTP/database regression checks, default India date, explicit-year handling, leap February and year rollover. Live Sarvam planner checks with preceding March history returned calendar_month January 2027 (zero) and March 2027 (155000 paise). Narration was mocked for those two targeted checks to minimize paid calls.


## Conversational routing and language correction

Adithya requested centralized prompts, a distinct personality, useful replies to questions such as "What can you do?", and replies in the user's language.

Created backend/app/prompts.py and moved planning, narration and smoke prompts there. Added direct conversational actions alongside spending/clarification. The frontend defaults to Auto and sends language_mode rather than forcing the initial English preference. Explicit header selection remains available. Returned language drives financial narration.

Live checks exposed malformed nested structured output, incidental fields in direct replies and English-only narration despite a native-language plan. The provider plan is now a simple object converted into the selected strict action contract. Strict schema preparation requires nullable fields and schema names include a content hash. Invalid provider JSON returns 502. Native-script narration is checked and falls back to a localized template with Python-inserted amounts.

Live English capability and selected Hindi replies worked. A Malayalam spending lookup resolved March 2027 groceries to 155000 paise. Generated Malayalam narration omitted the period placeholder, so the validated localized fallback was used. Provider interpretation may still fail and returns a clear service error, without executing invalid financial requests. All supported languages need broader evaluation.

Frontend TypeScript and isolated production build passed. Final backend regression count is recorded below. No migrations or financial-record changes were needed. Next increment is Adithya's review of prompt tone, the Auto selector and conversations before adding another financial tool or voice integration.

Final verification passed with 96 backend tests, frontend TypeScript, production build and whitespace checks. Final HTTP checks against the running API returned 200 for English capabilities with no spending query and Malayalam March groceries with generated Malayalam narration and net spending of 155000 paise. An earlier Malayalam narration used the fallback, verifying that path too.


## Total-spending contract correction

Adithya authorized the contract correction after "mere kharche kitne the pichle mahine?" failed. Reproduction confirmed that Sarvam selected spending_summary/last_month with category null, which the action rejected.

Spending action/request/result contracts now allow null category, meaning all observed expenses. Category resolution returns null and the repository omits the category predicate while preserving user/account/date/currency scope and expense-only filtering. Evidence accepts existing string/null category labels, so total spending includes untagged and otherwise uncatalogued expenses. Frontend types and rendering handle null scope as Total spending and missing evidence tags as Uncategorized. Centralized planning instructions route category-free spending questions directly to this scope.

Verification passed with 99 backend tests on preksha_test and frontend TypeScript. Tests cover total/refund arithmetic, income/transfer exclusion, original category lookups, unknown/untagged expense labels, and the exact Hinglish question through the HTTP/tool/PostgreSQL path. Live Sarvam checks returned 200 for that question with both current-date resolution and reference_date 2027-04-01. Ramesh's March total was 1250000 paise. The live model answered in Hindi native script despite the romanized input, so automatic script-style matching still needs follow-up evaluation. No database migration or financial-record edits were made.


## Repeated 502 investigation and fix

The previous total-spending fix did not cover all provider output shapes. Reproduction showed spending_summary/last_month/category null with an incidental end_date, rejected by the executable action's relative-date invariant. A second reproduction returned malformed JSON.

PlanningDecision.to_action now removes model dates for relative periods and non-applicable clarification scope before constructing the selected strict action. Custom dates, categories, identity/account scope and all financial validation remain checked. The conversation service permits at most one interpretation repair for schema/action validation or malformed/truncated JSON. It performs no tool execution until a valid action is obtained. Timeouts/provider availability errors do not enter repair. Repair instructions live in prompts.py and only validation locations/types are logged. The gateway explicitly rejects truncated completions. Exhausted repair returns a service error asking the user to try again rather than blaming their wording.

106 tests passed against preksha_test, including relative-date normalization, successful malformed/schema repair, bounded failure with no tool execution, and timeout/truncation handling. Three HTTP requests against the user's running reload server returned 200: the exact question, the question with a failed prior turn, and the same question with reference_date 2027-04-01. Actual-date queries resolved November 2026 with zero matching records. March returned Ramesh's total of 1250000 paise. No migration, data edit or frontend change was required.


## Central date module

Adithya requested a central module supporting this/last year, month, quarter and similar labels. Added backend/app/dates.py with DatePeriod, YearReference, DateQuery, DateRange, the Asia/Kolkata clock and deterministic resolve_period.

The date contract handles day/week/month/quarter/year/Indian financial year, named month/quarter/year, counted periods and explicit ranges. Current periods are to-date. Other calendar periods are complete. Weeks start Monday and financial years start April. Named months/quarters can explicitly refer to this_year/last_year/next_year, so the LLM no longer needs to compute a year. Incidental dates and numeric years cannot override relative labels. Unqualified named periods retain the most-recent-occurrence convention.

Conversation executable actions use the shared DateQuery. The provider plan carries year_reference, quarter and count. Prompts describe label selection. The previous service resolver is replaced by an import of the central function, preserving existing imports/callers. Overview defaults use the central India clock and overview's last-month calculation also delegates to the module.

Removed the frontend's fixed 2027-04-01 date. FinancialData fetches overview first and uses its as_of for accounts/transactions, while Ask passes it as reference_date. This aligns dashboard/chat to one dated snapshot. No schema migration or data edits.

209 tests passed with PREKSHA_DB=preksha_test. Calendar tests cover every advertised period, specific boundaries, March/April this year despite erroneous model year=2025, leap/century years, January/Q4 crossover, FY boundaries, label aliases, invalid inputs, overflow and India midnight. Frontend TypeScript passed. Live requests to the running API returned 200 for April this year (2026-04), March this year (2026-03), and last quarter (2026-07 through 2026-09); default overview as_of was 2026-12-26.

Remaining issue: existing fixtures are still dated March/April 2027. They now correctly produce no matches for 2026 history and lack current balance snapshots. Next data increment should align fictional history/balances/plans coherently to an agreed reference date without changing amounts or duplicating records. It was deliberately outside this date-module increment.


## Registered date resolver tool

Adithya requested exposing the central date module as a tool for dated AI questions. Added app/tools/dates.py with ResolveDateRangeTool and typed ResolvedDateRange output. Registered resolve_date_range alongside spending_summary in application lifespan.

ToolContext now carries a reference_date from the request/application, defaulting through the shared India clock for existing callers. DateQuery forbids reference-date and identity overrides in model arguments. ConversationService invokes the date tool before spending, passing only computed boundaries to the spending tool. General responses/clarifications still bypass tool execution. The planner sees the tool catalogue and instructions explain the two-tool sequence.

This preserves the bounded structured-plan architecture. The model supplies semantic date arguments and Python enforces the dependency order. No native provider function-calling loop, additional model round trip, new financial endpoint or schema migration was introduced. Existing direct calendar consumers keep using app/dates.py.

217 backend tests passed against preksha_test. New coverage checks registration, context-owned year resolution, argument injection, invalid custom dates, date-before-spending order, early failure and greetings skipping tools. Live API returned 200 and April 2026 for April this year. Next remains collaborative review before any wider agent-loop change.


## Analyst eval baseline

Added backend/evals/analyst_v1.json, scripts/eval_analyst.py, evals/README.md and offline grader regression tests. The fixed suite has seven conversations and ten turns, with regression/paraphrase labels and reference date 2026-04-01. An extra February INR 100 expense in the rollback-only test fixture makes month ranking nontrivial.

The runner invokes the existing ConversationService with real Sarvam and traced tools, preserving per-conversation history/scope. It records planner attempts, stage calls, tool order, structured response, failures by plan/execution/answer, latency and source/suite/fixture hashes. --case filters conversations. Exit 1 means scored failures. The saved baseline contains fictional fixture data only. Default local outputs are ignored.

228 backend tests passed. The live baseline passed 3/10 turns with failed-stage counts plan 6, execution 1 and answer 3. Failures include a planner operation masked by the English ranking override, custom dates replacing required symbolic labels, stale dates in a follow-up, intent errors, wrong script and a grocery paraphrase routed incorrectly. Both category report cases passed. Baseline failures are retained for follow-up engine work. The currency grader initially mishandled sentence-ending punctuation and was corrected with offline tests before the final baseline. Verified the outer transaction removed the fixture from preksha_test after completion.


## Voice input increment

Added VoiceInput.tsx and POST /api/transcriptions. The browser records up to 25 seconds using MediaRecorder, releases microphone tracks, sends audio to Saaras and places editable text into the current draft. The user sends the edited question through the existing conversation flow. New/profile changes/unmount cancel recording/upload; typed submit is disabled while recording/transcribing. Audio disclosure is visible.

The API streams the request with a 5 MiB bound, validates supported MIME type and supported language parameters, and handles empty audio, empty/oversized transcripts, timeout and provider failure. The existing adapter now accepts filename, content type and script_style with previous WAV defaults preserved. Auto language uses unknown; selected Hinglish uses translit mode.

233 backend tests passed. Frontend TypeScript and isolated production build passed. Live Bulbul-generated English speech was sent through the transcription endpoint, then into the conversation endpoint; both returned 200 and the report total was 2183000 paise. No physical browser microphone was available in this verification. User should review permission handling and accent/language transcription locally.


## Dynamic visualization contract and themed KPI rendering

Adithya approved execution-owned facts, narrator-selected references and a predefined frontend registry, with KPI colours matching the app. Added schemas/visualization.py, services/visualization.py and ExecutionAssets.tsx. Existing narration calls now receive execution facts and may return component references. Conversation responses expose execution/components while retaining legacy spending/monthly/report fields.

Validation drops invalid selections independently. Typed missing metrics stay unavailable. Simulation adapters derive income, expenses, closing/minimum balances, peak deficit, deficit days, first gap/recovery, savings rate, expense reduction and closing improvement. Date postponement alone produces zero expense reduction. Overview adapter preserves missing balance snapshots and nonpositive-income savings-rate unavailability. Commitments use dated remaining amounts.

The frontend registry renders KPI, cash-flow, comparison, commitments and grouped reports. KPI surfaces use softLavender #EDE3F0 and existing sage/terracotta tokens for status. Charts show zero and negative-balance highlights with shared comparison scale. Assets only appear for selected validated components, and count components across the conversation.

240 backend tests passed. Frontend typecheck/build passed. Live provider checks selected a spending KPI and category report KPI/table. Headless Edge verified exact lavender, two MUI chart surfaces and commitments rendering using real deterministic engine outputs, plus no mobile overflow.

Scope boundary remains explicit: spending/report responses are wired end-to-end. Simulation/commitments adapters and registry components are ready and tested; corresponding conversational tools still need integration. Some static chart legends/context badges remain English; dynamic narrator titles and number/date formatting follow response language.

## Reliable spending visuals and report narration

Python now selects the primary spending visuals from the validated plan and returned data. Nonempty category reports default to a total card and bar chart for multiple groups. An explicit table is respected. Monthly results have a data view and recorded spending summaries have a net KPI. Empty results omit assets. The narrator can translate matching labels. Grouped narration receives placeholder names and component references, with no raw paise or prior prose. Python computes a unique positive leader and includes a share only for nonnegative rows.

The approved live category check used three Sarvam calls. Planning selected the correct report. Initial narration copied raw paise. Replaying the same result through the revised narrator produced a valid template and one malformed chart reference. The service retained its validated chart and rendered ₹12,500 total and Education at ₹8,000 (64%). Offline verification covered the rolled-back PostgreSQL HTTP path, frontend typecheck and isolated build, plus Edge at desktop and mobile widths with a simulated narrator timeout. Both category eval cases now check component types. The full live eval suite has not been rerun. Adithya can review the result in Ask Preksha before extending the same approach to other tools.

## Shared visualization catalogue and chart changes

The registry in backend/app/visualizations/registry.py supplies the planner catalogue, allowed keys and dataset compatibility. The generator writes docs/VISUALIZATIONS.md and frontend/src/api/visualization.generated.ts. Both are checked by pytest. Normalized breakdown rows keep label and value. Pie and donut accept show_percentage and show_legend. Invalid shares use a table with an explanation.

The lifespan-owned conversation service caches up to 64 grouped snapshots in memory across users, scoped by user, selected accounts and response ID. A change_visualization plan reuses the original execution without rerunning financial tools or narration. Cache misses require clarification. Restarting the server clears snapshots.

254 backend tests passed including PostgreSQL and account isolation. Frontend typecheck and isolated production build passed. Headless Edge showed both charts inline and in Assets with a mocked planner and rolled-back fixture. Adithya can review the pie-to-donut flow. The multilingual-views live evaluation remains pending approval for paid calls.

## Chart routing and render tool

Grouped reports, monthly results and view-only changes now use render_visualization with trusted server-side data. A complete recognized chart-only command can correct a conflicting plan when a previous result was supplied. Requests containing filters remain with the planner. Logs record the raw and routed choices and the requested and final view with any fallback reason.

The three screenshot prompts produced bar, pie, pie both before and after on the rolled-back spending fixture. The original mismatch did not reproduce. After the change, both follow-ups called only render_visualization after planning. Eight live calls total. All 265 backend tests passed including forced planner conflicts and changed periods. Adithya reviews routing next. KPI removal, formatting and chart switching remain separate UI work.

## Compact financial cards and direct chart controls

Grouped answers retain the execution total and emit only the breakdown. Simple summaries retain their KPI. BreakdownCard uses the response ID and component index to share local Redux view preferences between chat and Assets. Direct switches reuse all rows without sending a message. Tables and bars initially show six rows with an expansion control. Pie and donut use all rows and hide when values are incompatible. The date caption uses the observed record bounds when available. Chart controls and expansion labels remain English.

Verified 265 backend tests, frontend typecheck and isolated production build. Headless Edge used the rolled-back spending fixture and mocked AI for the 12-category report. Desktop and mobile checks covered direct switching, matching views across Assets and chat, full expansion and no additional conversation request. Adithya can review the layout with a fresh grouped report.

## Four-person financial dataset

Validated `preksha_dataset` with its independent validator. The development database `preksha` at `127.0.0.1:5433` had two users and no chats. An atomic replacement imported Ravi Kumar, Meera Nair, Asha Patil and Harpreet Kaur with 16 accounts, 2,339 planned flows, 224 balance snapshots and 6,562 ledger entries. The test database was untouched. Repository overview checks returned all four users and balances. The seed CLI now accepts `--file` and a local-only `--replace` option.

Frontend profile selection now uses the four imported users. Home uses their actual overview and question suggestions. Explore shows a small overview drawn from the database. The previous scenario-specific Explore components remain in source for a later design review, but are not shown with the new histories because their values belong to the old personas. The new expense categories are available to the planner. Category-specific reporting for income, transfer and adjustment categories remains outside the expense-report tool. The supplied dataset directory is ignored by `.gitignore`, which was already modified when this work began.

Verification included the supplied validator, database row counts, four repository overview calls, 265 backend tests against `preksha_test`, frontend typecheck and build. The frontend build outputs were restored after verification.

## Explicit month filters
A missing period on grouped reports defaulted to all history. Simple last/current month phrases now override missing or conflicting spending plan dates before the calendar tool runs. Charts show the requested bounds. Comparisons remain planner-owned. Verified 276 tests on preksha_test and November 2026 totals for all four local profiles with a mocked planner. No live Sarvam call. Next, Adithya can review the same prompt in Ask Preksha.

## General date selection supersedes the month matcher
Removed the month-specific parser. The planner quotes date_mention from the latest question and selects a date label, or returns explicit null for an undated request. Python checks the quote and parameters, retries inconsistent plans once, preserves intentional follow-up windows and otherwise defaults to calendar year to date. All three spending paths resolve dates through the same tool. A model that misses both the quote and period can still incorrectly select the default.
274 backend tests passed against preksha_test. Verified year-to-date and November queries for four local profiles with mocked plans. Added category-explicit-period to analyst evals. Adithya owns live testing. No paid calls made.

## Independent language and date extraction
TurnExtraction sees only the latest message and reference date before planning. Explicit language requests win, then manual selection or Auto detection. Ask Preksha passes the last reply locale or profile preference as a fallback for neutral input. Python validates date evidence and locks the response locale. Ambiguous dates require clarification before a financial lookup. The existing calendar tool resolves explicit, inherited or year-to-date periods.
One additional model call per normal turn. Script checks cannot distinguish languages sharing a script. 282 backend tests passed with mocked Sarvam and preksha_test, plus frontend typecheck. Adithya owns live verification, including auto-english-correction and category-explicit-period. No paid calls made.

## Follow-up questions and answer checks
Ask Preksha now sends localized follow-up pills using the originating turn history and scope. Narrators can rank supported question keys. Python supplies safe defaults, an evidence score and completed checks for spending queries. The four points cover matching records, explicit dates, a ledger span covering those dates, and reconciliation with the returned figures. The range query uses combined INR ledger bounds, which cannot establish continuous coverage. Empty results have insufficient evidence. Chart-only changes preserve the checks and mark reuse. No streaming or extra model call. Checklist labels remain in English.
285 tests passed on preksha_test. Checked the four seeded users with mocked Sarvam, frontend typecheck and a temporary production build. Headless Chrome with a mock API expanded the evidence panel and sent a scoped follow-up at 1366px and 390px. Adithya owns live Sarvam review, including the suggested questions and confidence thresholds.

## Shared historical query service
FinancialQueryService now compiles and validates scoped SQLAlchemy SELECTs for grouped reporting, monthly discovery and ranking, and summary evidence. The planner receives a curated catalogue of real ORM columns, measures, groupings and filters. Granularity is separate from period. Monthly spending defaults to the calendar year through the reference date. Income, savings and transaction counts use the same compiler. See docs/FINANCIAL_QUERIES.md for semantics and the supported scope.
Verification covered 304 backend tests with preksha_test, frontend typechecking, a temporary production build, and read-only checks of aggregation and monthly spending, income and savings against four seeded profiles. Sarvam was mocked. Adithya owns live testing of monthly-spending-series and the new catalogue. Review missing-bucket and comparable-period rules together before implementing trend calculations or comparison metrics. Anomalies and Explore remain deferred.

## Conversation response codes and undated payment-method reports
An unquoted date parameter failed extraction twice before planning. Complete undated catalogue questions now discard incidental date defaults, and matching grouping/total pills use predefined actions with the originating scope. Unresolved date conflicts lead to localized clarification without executing a financial lookup. HTTP 200 outcomes include answered, clarification, no_data and unsupported. Invalid upstream output, unavailability and timeouts retain distinct 502/503/504 errors. README records the contract.
306 backend tests passed on preksha_test. Frontend typecheck passed. Verified typed and clicked payment-method queries for four local profiles with mocked extraction and narration. Adithya owns the live Sarvam check. No paid calls were made.

## Structured conversation prompts
Adithya's section helpers are now the project convention in AGENTS.md. Restored date clarification text for every supported locale, moved follow-up instructions out of the service, separated monthly series from ranking, clarified boolean fields and isolated repair instructions by stage. Backend import succeeded and 311 tests passed against preksha_test with mocked Sarvam. Adithya owns the remaining live inference check.

## Live analyst evals
Expanded to 21 conversations and 30 turns. Added model-stage grading for preset pills and enforced a cross-turn call limit. Live sarvam-105b used 86 of 100 approved calls. 12/30 turns passed. See backend/evals/STRUCTURED_PROMPTS.md for every failure. Raw local report is backend/evals/structured-prompts.local.json. Verified rollback and 314 offline tests. No inference changes made. Next, jointly review period versus grouping failures and mistaken scope inheritance before changing prompts or running another paid suite.

## Task-specific Sarvam settings
The gateway now uses separate reasoning and completion budgets for extraction, planning, narration and conversational replies. Repairs retain the task. Eval reports capture settings and per-turn tasks. 318 offline tests passed. The approved live comparison used 86/100 calls on preksha_test. See backend/evals/STRUCTURED_PROMPTS.md. The planner still confuses date ranges with grouping. Adithya and Codex to review that contract before further changes.

## Focused reporting fix and hackathon scope
Only the planner selects a grouping. Extraction handles language and period. The date tool, query compiler, UI and narration path are unchanged. Grouped filters require quoted or literal evidence or prior scope. A second unsupported filter plan requests clarification. Offline verification passed 343 tests on preksha_test.
The live fixture reference date was 1 April 2026. First pass used 18/30 calls and passed 3/6 cases including last-month categories (INR 21,830), monthly and quarterly series. After adding filter checks and language repair, the approved repeat of only the failures used 8/12 calls. UPI categories passed (INR 6,930). English clarification used the right language without a query but missed the extractor flag. Two groupings returned monthly totals instead of clarifying. Narration can label a month as a category. Reports in backend/evals/grouping.local.json and grouping-repair.local.json. The complete revised suite was not run live.
Pause reporting work here. Adithya and Codex to agree on the first historical spending replay using the existing cash_flow.simulate function, including eligible purchases, refunds and opening balance.

## Full live eval after grouping changes
The current 31-turn suite passed 16/31 using 90/100 calls with the isolated fixture. Local report in backend/evals/grouping-full.local.json. Regrading task-settings.local.json with the current grader gave 13/30 on shared turns versus 16/30 now. Seven gained and four lost. Plan failures fell from 14 to 10, execution failures from 9 to 8 and answer failures from 16 to 13. Structured errors rose from 2 to 3. Single run only.
Last-month category and March UPI category totals passed. The new two-grouping case missed clarification. Payment-method grouping incorrectly restricted to UPI using the generic phrase "payment method" as evidence. Single-day cabs returned March spending and Malayalam total spending returned groceries. Adithya and Codex to review these correctness risks before relying on affected reports. No runtime changes.

Ask Preksha hides the confidence badge and evidence score with showConfidence in AnswerDetails.tsx. Verification steps and assumptions remain visible. Frontend typecheck passed. Next milestone remains historical replay design together.

## README and narrated walkthrough
Captured 22 browser screenshots covering 12 language options and four profiles. docs/preksha-demo.mp4 is a 126-second English narrated recording with an adjacent timed script. Replayed selected service responses from 35 of 60 approved Sarvam calls, including preset prompts and fallback wording. Checked four YTD totals against the fictional ledger, inspected browser captures and decoded video and audio. Free-form fuel and delivery queries sometimes returned all expenses. No application changes. Adithya to review the walkthrough before sharing. Next engineering task remains joint replay design.

V1 demo revised to 128 seconds with original opening artwork, English synthetic narration, three language examples, four ledger comparisons and a roadmap ending. Explore is omitted. Two new preset reports used offline fallback narration. No additional paid calls. Checked the figures against the fictional ledger, reviewed scenes, decoded audio and video, and verified documentation links. Adithya owns final review before sharing.

## Isolated planner comparison
Added optional SARVAM_PLANNER_MODEL routing to Token Factory V2. No default change. The offline suite passed 346 tests on preksha_test. Used all 150 approved paid calls. See backend/evals/PLANNER_COMPARISON.md for per-case results. With fixed extraction, GLM Flash, DeepSeek Flash and Qwen matched 29/30 against Sarvam 105B at 15/30. The shorter prompt lost one match on each tested model. No live end-to-end run with an alternate planner yet. Adithya and Codex to review GLM Flash and approve a separate paid end-to-end comparison before any default change.

## GLM Flash planning enabled
FastAPI now defaults to GLM-5.3 Flash via Token Factory V2 only for planning and its repairs. Sarvam 105B handles extraction, direct replies and narration. An empty SARVAM_PLANNER_MODEL restores the original V1 route. Saaras input is connected. Bulbul remains adapter-only. The live test used 88/100 approved calls and passed 29/31 versus 16/31 on the same suite, with no failing plan or execution checks. See backend/evals/glm-full.local.json and backend/evals/PLANNER_COMPARISON.md. Offline suite passed 349 tests. Adithya and Codex to review remaining Hinglish script and EMI reply failures. Existing server processes may need restart.

## Look Back 1 ? historical percentage reduction
LookBackService(FinancialRepository(session)).run(user_id, request) uses explicit inclusive dates, scoped INR bank/cash/card accounts and an optional bank/cash replay account. The request in app/schemas/look_back.py accepts food_delivery, dining_out or discretionary and 1?100 whole percent over up to 366 days. No API, UI, LLM, new tables or persistence. This is retrospective analysis with hindsight.
Adithya chose per-account net spending with refunds held fixed. Calculate a half-up paise target capped at eligible purchases, then allocate it proportionally using cumulative rounding by date and ID. Exclude protected linked commitments. The shared cash_flow.simulate engine tracks transfers, refunds and adjustments as other net movements. Card settlement amounts stay unchanged. Replay requires a nonnegative prior-day snapshot, warns if closing evidence is absent and withholds mismatched balances.
Read-only local check on Meera, June through November 2026: 71 changed purchases across two accounts, INR 20,038 to 14,026.60. Salary account alone closed at 68,227 versus 69,340.90. No baseline gaps. PostgreSQL and offline checks passed 370 tests on preksha_test. Run from backend with PREKSHA_DB=preksha_test and uv run python -m pytest -q app/tests/test_look_back.py.
Next, Adithya and Codex review the result contract before exposing the service through a direct API and interactive Look Back. Credit-card settlement modeling and opening balance reconstruction remain deferred.

## Future Explore ideas

Adithya requested backlog only for goal setting, historical replay linked to future projections, explainable confidence and optional saved goals or runs that users can reopen, adjust and compare. See TODO.md under Future Explore ideas for review. Scoring and storage remain open design decisions. No change to the hidden Ask Preksha badge or application behavior. Documentation checked with git diff --check. Adithya and Codex still own the next Look Back contract review.

Documented all 32 fields across the five Look Back models using Pydantic descriptions. Verified generated schema coverage and 21 tests on preksha_test. No behavior changes. Next shared task remains reviewing the direct endpoint and comparison UI.

The README now links to docs/FINANCIAL_MATH.md. Verified the worked refund allocation, source links and 34 Look Back and cash-flow tests with preksha_test. No runtime changes. Keep examples aligned with formula changes. Adithya and Codex still own the Look Back endpoint and UI design review.

## Connected Look Back experience
POST /api/users/{user_id}/look-back calls the existing read-only service, with 404 for missing user/account and 422 for invalid input. Explore is now the live Look Back form with category, percentage, inclusive dates, selected accounts and optional replay account. Editing clears stale results and cancels requests. Results show per-account expense comparisons, daily cash balance chart, funding gaps, monthly reductions and replay closing balances, plus assumptions. Defaults use the six completed months before the overview date.
371 backend tests passed, including HTTP/PostgreSQL ownership and validation. Frontend typecheck and build passed. Real browser checks against the local development database verified Meera at 30% and 40%, expense-only mode, selection validation, persona reset and mobile width. No paid calls. Temporary verification server stopped. See docs/LOOK_BACK.md. Next, Adithya and Codex review the UI before GLM tool and Ask Preksha integration. No saved scenario or chat handoff yet.

Reconciled TODO.md against the connected implementation. Look Back has its own completed, conversational-integration and later-increment lists. Updated stale backend checklist entries with historical/future scope. Confirmed the endpoint calls LookBackService directly and no Look Back tool is registered. Documentation-only update. Adithya and Codex to review the UI before starting GLM planning and Sarvam narration integration.

## Conversational Look Back
Registered LookBackTool in FastAPI and added the GLM look_back action. Sarvam extracts dates/language and narrates calculated actual, hypothetical, reduction and cash-improvement facts. Braced placeholders are validated before formatting. Missing category/percentage must clarify. Default is six completed months. Server-owned scenario snapshots use the existing scoped 64-result cache for percentage/category/period follow-ups. No client-provided result amounts. Chat reuses KPI and comparison metadata and shows scope/assumptions through verification.
372 tests passed, including PostgreSQL conversation, narration fallback, follow-up preservation and cross-user isolation. Frontend typecheck/build passed. Browser replay of captured provider results verified chat, Assets and prior result IDs. Three live five-turn rounds used 13 calls each, 39/40 approved calls total. Final round passed 5/5 and generated primary/follow-up narration, with one six-month result using fallback. Reports in backend/evals/look-back*.local.json. The complete reporting eval was not rerun live after changing the shared planner schema. API calculations and future engine unchanged.
Conversational scope defaults to eligible accounts and the first bank/cash replay account, disclosed in assumptions. Explicit account changes use Explore. Direct Explore-to-chat scenario handoff, saved runs and strategy discovery remain pending. Next, Adithya and Codex review the connected chat before further operations or agentic discovery. Restart backend for the registry and prompt changes.

## Explore handoff increment
SimulationArtifact carries immutable Look Back results, owner, reference date, type and revision 1. Chat exposes Open Simulation. Explore fetches the user-scoped cached artifact and initializes its controls and result without replay or model calls. Returning restores the originating thread. Dirty controls hide the old result and Reset restores the executed artifact. Cache absence returns 410.
373 backend tests passed and frontend typecheck/build passed. Browser checks used recorded responses generated from the real Meera service with mocked providers. They verified June-November controls, INR 6,011.40 reduction, INR 1,113.90 cash gain, no simulation POST, reset, originating thread, persona isolation and expiration. No paid calls. This increment preserves the current layout. It does not add the side panel, global editable scenario state or bidirectional manual/chat revisions. Adithya and Codex own review of this handoff before the contextual side panel.

## Context-aware Explore completed
The shared workspace now includes compact controls, four KPI cards, spending comparison, daily balances with deficit shading, monthly reductions, monthly closing balances, funding-gap details, account/purchase accordions and calculation evidence. Ask Preksha uses the same result component in a structured answer with an assumptions card, cash strip and follow-up pills. The ivory/lavender gradient applies across routes. The sidebar exposes the current recent simulation.
The collapsible assistant sends the active scenario ID and revision into the existing conversation route. GLM selects explain_scenario, look_back or wider reporting. Explanations do not rerun the engine. Manual POST /look-back/scenarios and chat refinements share stable IDs and increment revisions with compare-and-swap checks around awaits. Redux keeps a separate draft and applies only the current request generation. Backend conflicts return 409; expired or cross-user scenarios return 410. Manual draft edits do not mutate the executed snapshot.
Verified 376 backend tests on preksha_test, four frontend reducer tests, TypeScript and production build. Live browser journey covered manual 30%, cash explanation, chat 40%, manual 25%, latest-result explanation, monthly/gap questions and wider reporting. These completed within the approved 50-call bound. Cash narration generated; monthly/gap checks used readable deterministic fallbacks. The isolated planner/reporting full eval was not repeated. Browser replay verified structured chat, no-rerun handoff, originating thread, persona isolation and fresh workspace. Normal ports 3000/8000 verified real manual API, shared gradient, mobile width and no page errors. Physical microphone recording was not retested.
Environment changes preserved. All UI calls now use apiFetch and frontend/.env PUBLIC_API_URL. Backend DB, provider and planner scripts read backend/.env. Included frontend/env.d.ts in TypeScript, removed a DB path print, normalized API trailing slashes and corrected seed/test/generator fixture paths. No credentials printed. Existing frontend/backend processes were restarted on 3000/8000 with their expected project commands. Temporary 3002/8001 test servers were stopped.
Screenshots in docs/screenshots/tour/explore-context.png and look-back-chat.png. Persistent saved simulations, native-language UI labels, linked card settlements, future simulation tools and autonomous discovery remain deferred. Adithya and Codex own review of the finished workspace and the next supported scenario operation.

## Personalized Explore landing and selected supporting views

Completed the approved increment on 28 December 2026. Explore root is a personalized landing using the last six completed months. The recommendation service retrieves scoped eligible spending, sends only category aggregates to GLM Flash through Sarvam Token Factory and validates at most three proposed percentage reductions. Server code supplies monetary totals, date scope and account IDs. Five-minute evidence-keyed caching and concurrent request coalescing limit repeated inference. Unsupported/invalid model output has an explicitly labeled data-based fallback. Harpreet has no eligible category evidence and gets an honest empty state without inference. This is not yet the iterative discovery/backtest agent.

Try this scenario executes the existing Look Back service. Custom text or reviewed Saaras transcription uses the existing conversation path and opens the resulting artifact, or continues clarification/reporting in Ask Preksha. The contextual assistant now has reference-style icons, black user bubbles, expand/collapse controls, icon-led follow-up pills, a computed initial summary and optional Bulbul Listen/Stop. Raw audio is not saved.

ScenarioPresentation exposes calculated metrics/datasets and typed visualization selections. GLM can choose supporting views using stable registry references; Python validates them and retains core comparison and material funding-gap evidence. The provider-facing choice deliberately excludes params/custom labels, because the first live selection added incompatible chart params to KPI cards. Optional presentation selection preserves financial revision and dirty drafts, coalesces requests and rejects stale revisions. Shared renderer assumptions can be suppressed inside the workspace to avoid duplicated evidence panels. All new endpoints preserve ScopedUser; read transactions finish before model calls.

Verification: 384 backend tests passed with PREKSHA_DB=preksha_test; the default non-DB run passed 377 and skipped seven DB tests. Five Explore reducer tests, TypeScript, production build and git diff whitespace checks passed. Approved live verification used 26/40 calls including speech. Four real fictional profiles were exercised: Asha, Meera and Ravi received distinct eligible suggestions and model-selected presentation; Harpreet returned no_data. A transient invalid recommendation used the labeled fallback; later Ravi and Meera checks returned model suggestions. Bulbul returned valid audio chunks; browser speaker playback and physical microphone recording were not tested.

Browser checks on ports 3000/8001 verified Meera card execution, scenario explanation, initial summary/Listen, custom text-to-simulation, upcoming Look Ahead state, Harpreet empty state, panel expansion/collapse, mobile width and no page errors. Meera's June-November 30% food-delivery run returned INR 6,011.40 expense reduction and INR 1,113.90 additional replay-account cash. Screenshots: docs/screenshots/tour/explore-landing.png, explore-personalized.png and explore-personalized-mobile.png. Local verification reports/budget are under backend/evals/explore-*.local.json.

One live English custom query was extracted as hi-IN in Auto mode and narrated in Hindi. Its financial result was correct. This existing shared language-detection issue remains to review; no unrelated routing rewrite was made. The computed initial summary and application labels remain English. Look Ahead, purchase skipping, additional categories, saved scenarios, linked card settlements and iterative evidence-led discovery remain pending. Adithya and Codex own reviewing the result and selecting the next narrow increment. Normal backend/frontend stay on 8000/3000; the capped 8001 verification server is stopped at handoff.

## Ask Preksha welcome and Assets polish

Implemented the requested UI-only increment. Empty conversations have no page header/balance bar, tighter welcome spacing and a subtitle explaining spending analysis, period comparisons and historical replay. WelcomeTitle cycles English, Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu and Hinglish with grapheme-safe typing/deletion. Its accessible heading remains stable; reduced-motion users see a static English title. The animation unmounts when a conversation starts.

Assets now opens from an icon-only circular white bordered button with a tooltip. The white panel spans the page height from beside the chat header, independently scrolls and includes close, resize/drag and expand/restore controls. Drag the header handle or panel boundary to resize; keyboard arrows on the separator resize too. Compact cards preview the existing component references and calculated data. Selecting a card scrolls to its answer. Mobile uses a full-width panel within the page and closes it when selecting a result. Source chart/table results remain inline in chat.

TypeScript and production build passed. Browser verification replayed a previously recorded service result, used no paid model calls, and checked header visibility, typing/deletion, reduced motion, tooltip, full-height white background, pointer and keyboard resizing, expansion/restoration, card navigation, close and mobile overflow. No page errors. Screenshots: docs/screenshots/tour/ask-welcome.png, ask-assets.png and ask-assets-mobile.png. Backend/provider behavior was unchanged; no backend test rerun was needed. Adithya owns visual review before the next increment.

## Side-panel resize correction

Removed the vertical left borders from the Explore Ask Preksha panel and chat Assets panel. Both now share SidePanelResizeHandle: a visible grip centered on the left edge, pointer capture for horizontal dragging and keyboard arrow support. Removed the top-right Assets drag icon; expand and close remain in the header. Expanded widths accommodate manual resizing. Browser checks with recorded data verified centered grips, zero left border, pointer/keyboard resizing and Explore expand/restore. TypeScript and production build passed; no paid calls. Adithya owns visual review.

## Neon development database

Adithya requested a development environment for Render deployment. Created Neon branch dev (branch ID br-super-cell-bsn5jjfd) from the linked project, expiring 4 January 2027 under the configured 7-day branch policy. Neon CLI checkout populated backend/.env with the dev branch URL and pinned backend/.neon to dev. Do not expose environment values. Added backend/.env to backend/.gitignore.

Updated db.database_url() to prefer DATABASE_URL from process environment or backend/.env and normalize PostgreSQL URLs to psycopg. Local Docker configuration remains the fallback. Both Async SQLAlchemy app/seeder use and sync Alembic use this function. Applied all migrations through 21f03c4e7b0b (head). Idempotently seeded backend/data/mvp_finances.json; verified 1 user, 2 accounts, 4 account balances, 6 ledger entries and 8 planned cash flows in Neon dev. The seed script reported 21 fixture rows. No existing rows were replaced.

The MVP fixture is small and only supplies one user. There is also a separate spending_finances.json dataset; the two were not combined. Adithya should confirm which demo dataset belongs in the Render-connected dev DB before seeding more profiles. Render should receive DATABASE_URL from backend/.env (pooled URL is suitable for the async app); keep DATABASE_URL_UNPOOLED for migrations if desired. Current local backend process may still have its old local connection until restarted. Next: deploy the backend with Neon dev DATABASE_URL and verify one read-only API request; do not point deployment at production branch.

## Unauthenticated demo rate limits

Added DemoRateLimitMiddleware before API routing. Provider-triggering POST routes are throttled by client address: chat 6/min and 40/hour; Saaras transcription and Bulbul speech 3/min and 15/hour each; Explore recommendations 4/min and 24/hour; KPI presentation 6/min and 36/hour. All paid AI endpoint requests share a process-local rolling 24-hour cap of 120. Scenario execution is capped at 12/min and 100/hour. Rejections return 429, Retry-After and code rate_limited before the route reads audio/request bodies.

Limits are intentionally in memory and apply per backend process. Render should use one backend instance for the demo; horizontal scaling requires a shared limiter store. Address identity depends on trusted proxy forwarding configuration, so verify request.client.host behind Render before treating per-user fairness as guaranteed. Thresholds are configurable in DemoRateLimiter defaults, not yet environment-configurable. No new tests were run per session instruction; only git diff --check was run. Adithya should review thresholds and Render proxy behavior before deployment.


## Conversational follow-up and Auto language fixes - 28 December 2026

Financial report answers now return a reusable report scope containing the measure, grouping, ordering and active filters alongside the date range. A follow-up with a new explicit period can inherit that scope and replace only its dates, including when the planner labels a concise month follow-up as a monthly spending breakdown. The planner instructions state this behavior. This keeps the short "How much in Feb?" follow-up on the same measure/filter path as the preceding March question instead of defaulting to year-to-date.

In Auto language mode, when the language extractor omits its language on a Latin-script first turn, the service now treats the message as English rather than using the profile's preferred language. Explicit language selection and model-detected language remain respected. This fallback is intentionally modest; romanized Hindi depends on the extractor identifying Hindi/Hinglish.

Added mocked regression cases for both issues. One backend pytest pass (with `PREKSHA_DB=preksha_test`) reported 377 passed and 9 failed. The failures included legacy monthly-summary follow-up expectations, which prompted a final adjustment to keep that path on the summary tool, plus HTTP failures; the PostgreSQL conversation integration trace shows the shared rate limiter returning 429 where the test expects 200. The suite was not rerun after that adjustment. The combined command stopped at the backend failure, so frontend tests/typecheck/build did not run. No live paid AI calls were made. No schema or database migration changed. A consolidated verification pass remains outstanding.


## Loading states - 28 December 2026

Added reusable warm ivory and lavender loading components in `frontend/src/components/LoadingStates.tsx`. Explore recommendations now show card skeletons in place of the centered spinner. Home, Profile and Explore use page-shaped skeleton layouts while financial context refreshes, including KPI/chart and transaction-row placeholders. The first workspace load shows a centered Preksha loader. Route changes show a short mauve top progress bar.

The existing Ask Preksha request loader is unchanged so its final design can be chosen separately; no streaming-specific loader was added. Static diff checks are clean. No tests or builds were run in this increment.


## Transparent workspace and simulation loaders - 28 December 2026

Removed the white card surface from `WorkspaceLoader`, allowing the global ivory/lavender page gradient to show through. The loader accepts a title and subtitle and is reused when Explore fetches an opened simulation, with scenario-specific copy. No tests or build were run for this visual update.

## Ask Preksha staged response loader - 28 December 2026

Replaced the single-line pending indicator with a compact ivory/lavender response card in `frontend/src/components/LoadingStates.tsx`. `AskPrekshaPage` mounts it only under its existing local `pending` flag around `sendConversationTurn`; request handling, error display and draft restoration are unchanged. Four Preksha-specific guide stages advance gently without marking previous stages complete or claiming that API operations have finished. The card states that stages are illustrative because live progress is unavailable. Reduced-motion preference disables timed transitions and the pulse animation. The accessible status announces that a response is being prepared and that the stages are not live progress. Its minimum height reserves space in the existing message column.

No tests, typecheck, build or browser review were run, as requested. Adithya and Codex should review the rendered chat loader and reduced-motion behavior before moving to another increment. Explore's WorkspaceLoader and other page skeletons are unchanged.

## Ask Preksha thinking indicator adjustment - 28 December 2026

At Adithya's request, replaced the misleading staged sequence with a compact thinking indicator. While the existing local conversation request is pending, a soft Preksha-mark halo and three dots animate beside rotating non-progress phrases. Auto mode uses English; selected mode uses the selected language, including romanized Hinglish. The phrases do not claim that a specific backend operation ran or completed. Reduced-motion preference leaves the phrase static and disables all loader motion. Accessible status text is localized and stable while visual phrases rotate. No request/API behavior changed.

No tests, typecheck, build or browser review were run. Ports 3000 and 8000 were unavailable during review. Adithya and Codex should inspect the updated indicator in a running chat, especially selected-language rendering and reduced-motion behavior.

## Explore recommendation rate-limit correction

Explore's recommendations effect can be replayed by React StrictMode. Cleanup aborted only the component's fetch waiter, while the request could already have reached the backend rate-limit middleware. The backend checks the per-address and daily counters before its own five-minute cache, so duplicate requests consumed slots even when inference was coalesced or cached.

The frontend now shares in-flight recommendation requests and caches successful results for five minutes by user, reference date and language. Component aborts no longer cancel the shared request; failures clear the entry for a later retry. HTTP 429 responses display the backend Retry-After delay and preserve the custom-scenario path. Rate-limit thresholds and the shared daily cap were not changed.

No tests, typecheck, build or live API checks were run. Adithya and Codex should confirm one Explore landing loads suggestions without duplicate requests and verify the 429 message after the backend is available.

## Default demo profile - 28 December 2026

Changed the frontend's initial selected persona from Ravi to Meera in `frontend/src/store/appSlice.ts`. Other profile switching and per-persona conversation state are unchanged. No tests or build were run.

## Transaction management and queued statement review - 28 December 2026

Added a Transactions route with account cards, server-side search, kind/category/account/tag/date filters, pagination, and category/custom-tag editing for existing ledger rows. Recorded date, amount and account are immutable through this API. The upload route accepts a PDF under 20 MB, creates a user-scoped Preksha import job, and returns its ID. A background worker submits queued bytes to Sarvam Document AI with that ID as an idempotency key, deletes the stored PDF bytes after provider acceptance, polls the provider job, and saves normalized draft rows and extraction confidence/source page. Jobs resume after a process restart. Sarvam calls and review rows are separate from the financial calculation engine.

The review route shows the detected institution/suffix, asks for an existing INR bank/card account when no unique match is found, checks possible duplicates against that account, and lets the user correct draft fields, categories and tags. Approval inserts only selected ready rows into that account's ledger in one database transaction; duplicate rows are skipped. The original PDF is not retained after provider submission. Added tables for tags, assignments, import jobs and draft rows plus an optional account suffix in migration `c7a4b2e90d11`. No direct bank connection was added.

Verification: Python compileall and git diff --check passed. Frontend typecheck has only the existing missing declaration errors for several MUI icon modules in untouched components; no errors were reported in the new transaction pages. No tests, database migration, browser check, or paid Sarvam call was run. Next: apply the migration to the intended development database, check one upload/review/approval journey with a fictional PDF and inspect actual Sarvam response shape and account matching. Adithya and Codex should review the UI together before extending transaction import behavior.

## Transaction import review follow-up - 28 December 2026

Reused one duplicate rule for review and approval: same account, date, signed amount and kind; match references when both records have one, otherwise compare the trimmed description. This keeps the preview and final insert aligned when an existing entry lacks a bank reference. It remains a heuristic, so identical same-day purchases without references can still need manual review.

Observed account balance snapshots remain untouched when historic ledger rows are imported, since those bank-reported balances may already include the statement activity. Transaction account cards now label each balance with its snapshot date, and the review screen states this rule before approval. No automatic balance reconstruction or backfill was added.

Confirmed backend/.neon selects the Neon dev branch and the database was at Alembic revision `21f03c4e7b0b`. Applied migration `c7a4b2e90d11`; `alembic current` now reports `c7a4b2e90d11 (head)`. Python compileall and git diff --check passed. No test suite, browser journey or paid Sarvam extraction was run. A fictional statement upload and actual provider-result inspection remain unverified.

## Transactions visual alignment - 28 December 2026

Aligned the main Transactions view with Adithya's supplied reference: the route uses the available content width, account cards show distinct icon tones and compact balance placement, the visible filters use search/kind/tag pills, and transaction rows use merchant icons plus small account and tag badges. Category and date filters remain available under More filters. Shared `TransactionControls.tsx` owns category labels, icon circles, account/tag pills and compact selectors; the import review page reuses those controls. No transaction API or import behavior changed in this visual increment.

Static diff checks passed. Frontend typecheck still fails only on pre-existing missing declaration files for MUI icons in untouched components; no new transaction component errors appeared. No tests or browser review were run. Adithya and Codex should visually review desktop and mobile Transactions screens against the reference.

## Transactions reference corrections - 28 December 2026

After Adithya's visual feedback, set explicit Commissioner control/card text and Fira Code account amounts, replaced account icons with distinct all/savings/current/credit shapes, and removed the icon from Merchant & Category rows. The initial query now uses the backend's current `as_of` month from its first day through `as_of`; the active month is shown beside Filters. The page requests 20 rows, renders no more than 20, and paginates beyond that. Other filters remain user-editable. No backend behavior changed. `git diff --check` passed; frontend typecheck continues to show only existing missing MUI icon declarations in unrelated files. No tests or browser review were run.

## Transactions filter refinement - 28 December 2026

Reduced the managed Transactions page size from 20 to 10. Search, kind, tags, category and date filters are now always visible. Category, tag and date controls sit alongside the All tags pill and have icons; the kind pills share the same sand color while selection stays black. The extra tag dropdown reaches tags beyond the first six displayed pills. No API behavior changed. Static diff checks passed; typecheck still reports only the existing unrelated MUI icon declaration errors. No tests or browser review were run.

## Compact transaction selectors - 28 December 2026

At Adithya's request, All tags is now the only tag selector and reset control; its adjacent quick tag pills remain shortcuts. Removed the redundant More tags dropdown. Shared TransactionSelector now uses a small Commissioner-styled popover list instead of the default MUI Select menu, affecting category and account selection in both transaction screens. Date filters use a matching compact pill input. Static diff checks passed; typecheck still reports only the pre-existing unrelated MUI icon declaration errors. No tests or browser review were run.

## Transactions loading state - 28 December 2026

Replaced the Transactions route's plain centered spinner with a page-shaped skeleton matching the shared ivory/lavender loading components: header, account cards, filters and transaction rows. Statement review also uses a matching skeleton while financial context or the import job loads. In-flight extraction keeps its distinct job status card. `git diff --check` passed; typecheck still reports only the pre-existing unrelated MUI icon declaration errors. No tests or browser review were run.

## Transactions loader correction - 28 December 2026

Adithya requested the same centered Preksha loader as the landing workspace. Transactions and statement review now reuse `WorkspaceLoader` with route-specific labels for financial context and import-job loading. Removed the transaction-specific skeleton components added in the preceding increment. The in-flight extraction job status remains a separate status card. No tests or browser review were run; typecheck still reports only pre-existing unrelated MUI icon declaration errors.

## Home landing cleanup - 28 December 2026

Preserved the Home hero, KPI cards, lavender prompt card and upcoming-obligations card. Removed the overlapping “Something to think about” card, leaving the remaining prompts as keyboard/pointer-accessible buttons. The greeting follows India local time. Available balance now says it is a recorded balance as of the overview date; missing balance remains “Unavailable.” When no transaction history exists, the prompt card and recent section offer a statement-upload path instead of implying a detected pattern.

Extracted `TransactionTable.tsx` from Transactions and reused it on Home. FinancialDataProvider now fetches five latest managed transactions through `GET /managed-transactions`, providing category, tags and account references; the older ten-row read endpoint is no longer used by Home. Home’s View all link passes a date range spanning its oldest visible row through the overview date, and Transactions accepts that range while retaining its current-month default for ordinary navigation. No AI call was added. `git diff --check` passed. Frontend typecheck still reports only pre-existing missing MUI icon declarations in untouched components. No tests or browser review were run; Adithya and Codex should review the rendered desktop/mobile Home page and the View all handoff.

## Home Explore suggestions and recent table styling - 28 December 2026

After financial data loads, `FinancialDataProvider` requests Explore recommendations once for the active user, overview date and selected language. It uses the existing shared five-minute in-flight/success cache, so opening Explore shortly afterward reuses the same result without another paid recommendation call. Home shows up to three returned scenario titles and rationales; each opens Explore for review and execution. Starter questions appear while suggestions load, when the request fails or is rate limited, or when no supported suggestion is returned. If there is no transaction history, Home keeps the statement-upload message and skips the recommendation request. Renamed the card accordingly without changing its lavender design.

The shared transaction table has a Home surface option: a soft lavender column header inside a bordered inset. Transactions retains its sand header. `git diff --check` passed. Frontend typecheck still fails only on the previously known missing MUI icon declarations in untouched components; no new errors were reported. No tests, browser review or live paid calls were run. Adithya and Codex should review Home and Explore navigation, including rate-limited fallback and the recent-table appearance, in a running app.

## Home question ideas and loader - 29 December 2026

Home now keeps generated Explore scenarios in the left supporting card and uses the right card for “Questions to explore,” replacing the static upcoming-obligations card. Each demo persona has eight sample questions spanning trends, comparisons, explanations and what-if situations. Four are visible at a time; “More ideas” switches sets locally. Selecting one places the question in the Ask Preksha draft and opens that route. These are persona-specific prompts, not claims that a pattern was detected. The three prompt links beneath Home's main input were removed. When recommendations are pending or absent, the scenario card shows a neutral Explore entry point instead of duplicating sample questions.

Home now uses the shared centered `WorkspaceLoader` for subsequent financial-data loads; AppShell already used it on first app load. The unused Home skeleton and its Home-only pieces were removed from `LoadingStates.tsx`. `git diff --check` passed. Typecheck still reports only the known missing MUI icon declarations in untouched components; no new errors were reported. No tests, browser review or live AI calls were run. Next: review the rendered Home layout, question rotation, Ask draft handoff and loading state with Adithya.

## Home question card visual alignment - 29 December 2026

Aligned “Questions to explore” with the adjacent Scenarios card: equal-width columns, the same ivory/lavender gradient and border, matching header spacing, a question icon, and white question rows with the same inset icon circle, padding and radius as scenario rows. The question text is primary and its type is the secondary caption. “More ideas” now follows the adjacent text-link treatment. Question rotation and Ask draft behavior did not change. `git diff --check` passed; typecheck still reports only the previously known missing MUI icon declarations. No tests or browser review were run. Adithya and Codex should review desktop/mobile alignment in the running Home page.

## Home card spacing and transaction heading - 29 December 2026

“More ideas” now uses the same caption typography as “Explore decisions” instead of inheriting MUI Button weight. Questions now places its subtitle and rows in the same spaced stack as Scenarios, making the header-to-content gap equal. Recent account transactions now uses the same lavender gradient card, 24 px content inset, heading icon, header gap and caption-style View all action. Its shared transaction table remains inside a bordered inset. Both Home and Transactions use the same `TransactionTable`; table body text inherits the app's Commissioner font, while card headings use Plus Jakarta Sans. The table uses smaller type, which can make it look different despite the common font. `git diff --check` passed. Typecheck still reports only the known missing MUI icon declarations in other components. No tests or browser review were run; Adithya and Codex should inspect the three Home cards together.

## Shared transaction table typography - 29 December 2026

Increased the shared table's header and date text to 12 px, merchant and amount text to 13 px, and detail captions and account/tag pills to 11.5 px. Widened the table's minimum width slightly so the larger text has room; narrow screens retain horizontal scrolling. Home and Transactions both receive the change through `TransactionTable.tsx`. Font families remain Commissioner for table content and Plus Jakarta Sans for Home card headings. `git diff --check` passed; typecheck still reports only the known unrelated MUI icon declaration errors. No tests or browser review were run. Next: inspect table readability and horizontal overflow with Adithya.

## English statement extraction default - 29 December 2026

Removed the Statement language selector and its app-language initialization from the PDF upload page. The frontend upload helper no longer sends a language query parameter, so the existing backend default of `en-IN` is stored on new import jobs and passed to Sarvam Document AI. “Upload another” now opens the clean upload route. Existing jobs retain their recorded language; no schema or provider adapter changed. `git diff --check` passed. Frontend typecheck still reports only the known MUI icon declaration errors in other components. No tests, browser review or live Sarvam call were run. Next: visually inspect upload and review, then verify a fictional English PDF when paid provider testing is approved.

## Ask Preksha spoken replies - 29 December 2026

Ask Preksha now reuses Explore's `SpokenReply` control for saved Sarvam answers. Normal answers show Listen beside the Preksha heading; Look Back answers show it in the comparison card heading. Clicking Listen sends that answer text and its returned response language to the existing user-scoped Bulbul speech endpoint; Stop cancels or pauses playback. No audio request occurs until the user clicks. The shared control remains disabled for answers over 1,000 characters because the speech endpoint contract limits text to 1,000 characters. `git diff --check` passed. Typecheck still reports only the known missing MUI icon declarations, including those already imported by `SpokenReply`; no new errors were reported. No tests, browser review or paid speech call were run. Next: review both Ask answer layouts and manually verify playback after approving a live provider call.

## Statement review pagination and approval placement - 29 December 2026

The statement review table now displays 10 rows per page with page controls and a visible row range. This is UI-only pagination over the rows already returned by the import API; row edits and selections still operate on the full job, and the selected count states that it spans all pages. Moved the short “Approve & add” action from the crowded table footer into “Add approved rows to an existing account,” next to the chosen account. The account, selection and page are cleared when a different import job opens, preventing a prior job's choice from carrying into approval. The footer keeps only the bank balance note and pagination. `git diff --check` passed; typecheck still reports only the known missing MUI icon declarations. No tests, browser review or live extraction were run. Next: review a multi-page fictional statement, select rows across pages and inspect the responsive approval layout with Adithya.

## Statement approval control sizing - 29 December 2026

After reviewing Adithya's screenshot, changed the account section into a text column and a compact controls column. The account selector is above the “Approve & add” button; the button uses a 28 px minimum height, 11 px text and reduced horizontal padding instead of the global large contained-button dimensions. The account-match explanation stays under the section title. The selector and button stack on narrow screens. No approval logic changed. `git diff --check` passed; typecheck still reports only the known missing MUI icon declarations. No tests or browser review were run. Next: confirm the rendered alignment against the screenshot.

## Statement row actions - 29 December 2026

Clarified the review table's action column by splitting it into “Edit” and “Add.” Edit is now a small pencil icon with a tooltip and accessible row label. The checkbox remains available only for ready, nonduplicate rows; its “Add” heading, tooltip and accessible label explain that it controls inclusion in “Approve & add.” Selection behavior and approval payload are unchanged. `git diff --check` passed. Typecheck still reports only the previously known missing MUI icon declarations in other files. No tests or browser review were run. Next: review these columns and their responsive width with Adithya.

## AI-suggested Look Ahead scenarios - 29 December 2026

Replaced the Explore landing's fixed trip, break and subscription cards with a scoped Look Ahead recommendation endpoint. The backend gathers the selected INR bank/cash account, 60-day remaining planned flows and three-month eligible spending history, then asks GLM-5.3 through Sarvam Token Factory to choose up to three supported future experiment kinds. Supported kinds are income delay, purchase postponement, subscription pause, spending reduction and cash buffer. The server validates availability, uniqueness and parameters; provider failures return explicitly labeled data-based fallback suggestions.

Explore cards now open the Look Ahead workspace with the suggested account, horizon and starting label. The user still enters or confirms dates and amounts; no model-supplied financial fact is sent to the deterministic Look Ahead engine.

Verification: 13 focused Explore recommendation tests passed, including model, fallback and no-data paths. The frontend production build passed. `git diff --check` passed. Frontend typecheck still reports the existing missing MUI icon declarations and an existing ExecutionAssets type mismatch outside this increment. Browser/API verification and a live paid Sarvam recommendation call remain pending.

## Mixed Explore grid and StrictMode abort fix - 29 December 2026

Removed the separate stacked Look Ahead section from the Explore landing. All Scenarios now interleaves Look Back and Look Ahead recommendation cards in one two-column grid; Past and Future filters retain Look Back-only and Look Ahead-only views.

Changed Look Ahead recommendation requests so component unmount/StrictMode cleanup only aborts the caller waiter, not the shared provider request. The underlying request remains coalesced and a remounted Explore view receives the same result. AbortError is ignored by the page instead of shown as a warning. This follows the existing Look Back shared-request pattern.

Verification: frontend production build passed and the Explore route returned HTTP 200. A desktop headless screenshot remained in the financial-context loading state while waiting for local API data, so it did not complete visual card verification in this pass. React/AI abort and API browser behavior still need a running review.

## i18n and localized recommendation titles - 29 December 2026

Added i18next/react-i18next setup and a locale catalog for English, Hindi, Hinglish and the ten Indian native-script languages. App startup synchronizes i18n with the selected or persona-default locale and updates the HTML lang attribute.

Explore static labels now use i18n keys for title, filters, placeholders, card actions, statuses and footnotes. Look Back and Look Ahead recommendation titles are localized on the backend from the selected locale and Hinglish script style before the card is rendered. Rationale prompts explicitly request the selected language and script.

Recommendation requests now include script_style and cache keys distinguish native Hindi from romanized Hinglish. 13 focused recommendation tests passed before the localization assertions were added. Frontend production build passed. Live native-script browser review and a broader app-shell translation pass remain pending.

## Chat Look Ahead draft handoff - 29 December 2026

The conversation response now exposes `look_ahead_draft.kind`, `question`, `amount_mention` and `delay_days` to the frontend. The `explore_runway` follow-up no longer assumes a runway spending change: it carries the current response's draft into the Look Ahead workspace. The form maps draft kinds to expense/income scenario labels, applies `delay_days` to the suggested date, parses common rupee shorthand for the amount field and shows the original chat wording beside the confirm controls.

All chat-prefilled values remain editable and must be added/confirmed before simulation. The user is not committing the suggested amount or delay automatically.

UI result fixes:
- Percent metric formatting now shows decimal percentage values as percentages, rather than treating them as rupee values.
- Negative KPI and table values retain their sign.
- Execution-based analysis responses continue to render KPI cards and breakdown tables without `report` or `presentation`.
- `no_data` answers have a dedicated state instead of generic spending wording.

Verification: 11 backend Look Ahead and analysis tests passed and the frontend production build passed. Browser review of savings-rate formatting, negative tables, execution-only tables and no-data rendering remains pending.

## Home question auto-submit - 29 December 2026

Home now routes text questions into Ask Preksha with an `autoSubmit` navigation state. Ask Preksha waits until financial context and the Redux draft are available, then sends the question once and removes the route state. This applies to the Home input and persona question cards. The voice button and ordinary Ask Preksha navigation remain draft-only.

The auto-submit effect now defers the request until after React StrictMode's
development-only effect cleanup replay. This prevents the first mount cleanup
from aborting the request after its one-shot guard has already been consumed.
Frontend build passed; a running-browser submission check remains open.

Verification: frontend production build passed and 5 existing Explore Redux state tests passed. No browser test was run for the Home-to-Ask route.

## Ask Preksha saved-tag mentions - 29 December 2026

Typing `@` in the Ask composer now loads the active user's saved transaction tags and offers a compact keyboard-accessible picker. Selecting a tag inserts its exact saved name into the question, such as `@junk-food`; Arrow keys, Enter and Escape work in the list. The request shape is unchanged. The backend gives exact `@` mentions priority over loose name and description keyword matches, then uses its existing user-scoped tag query. Historical tag follow-ups still carry scope tags through the existing chat state.

Verification: 5 focused frontend tests and 4 focused backend tests passed. Local browser review showed Meera's `junk-food` and `south-indian` options and confirmed selecting `junk-food` inserted it in the composer without sending a provider request. Frontend typecheck reported only the existing missing MUI icon declaration errors. A production build was blocked by an EPERM unlink on the existing `frontend/dist/images/ananya.png`; the running development page rebuilt and rendered the picker. A live Ask answer using a selected tag remains unverified because it would make a provider call.

README updated with the `@` picker workflow, exact-match priority, example questions and the requirement to apply tags to transactions. Documentation-only review used `git diff --check`; no additional tests were run for this README update.

## Automatic chat language and Sarvam Translate documentation - 29 December 2026

Removed the sidebar language selector in expanded and collapsed layouts. Profile still displays stored language preferences but no longer turns them into a response-language override. The application store starts in Auto and no UI action switches to selected mode. Ask Preksha no longer uses the previous answer language as its Auto fallback; the backend's Sarvam language extraction determines each current question's target language. The README now names Sarvam Translate (Mayura v1) and describes the English planning route, translated output and figure checks.

When Mayura cannot translate an answer, the backend tries its existing native-language response route and rejects a mismatched-language result instead of returning the English financial answer. Exact saved `@` tag names are appended to the translated planning text after checking against the active user's tags, so a translated question retains the selected tag. No financial query contract changed.

Verification: local desktop browser capture showed the sidebar without the selector. Eleven focused mocked translation/tag tests passed. Frontend typecheck still reports the previously known missing MUI icon declaration errors, with no new errors in these files. A live multilingual provider check and narrow-screen sidebar review remain open; no paid provider call was made.

## Error screens - 1 January 2027

Blocking financial-data, saved Explore scenario, and statement-review fetch failures now use a shared branded error screen with a retry action and optional back navigation. A failed statement-processing job offers a new upload. The shared financial-data retry calls the existing context reload; scenario and import retries refetch their existing resource. Local edit and validation feedback remains inline.

Verification: `git diff --check` passed. Frontend typecheck reports only the existing missing MUI icon declarations outside this change. Production build was blocked by `EPERM` when copying `dist/images/ananya.png`; a build to a fresh temporary output directory was also blocked by `EPERM` creating that directory. Browser review of desktop and narrow error screens remains open.
