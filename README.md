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

- PostgreSQL 16 in Docker Compose, with development (`preksha`) and test (`preksha_test`) databases.
- Async SQLAlchemy sessions managed by the FastAPI lifespan and Alembic migrations (users, accounts, dated balances, ledger entries, planned cash flows, chats, and messages).
- Read-only financial REST APIs (`GET /api/users/...`) for accounts, balances, transactions, planned cash flows, and monthly overviews.
- Pre-tagged spending-summary service supporting individual categories, groups (e.g., food, transport, health), and unfiltered total spending, with gross, refund, net, and evidence references.
- Central calendar & date resolution module (`backend/app/dates.py`) and `resolve_date_range` tool supporting India-time relative periods, named months/quarters/years, Indian financial years, and custom ranges.
- Connected Sarvam AI conversation endpoint (`POST /api/users/{user_id}/conversation-turns`) using `sarvam-105b`, bounded planning with one validation repair retry, deterministic tool execution (`resolve_date_range` → `spending_summary`), and localized placeholder-filled narration with fallback templates.
- Pure daily, single-account simulation engine (`backend/app/services/cash_flow.py`) with baseline/scenario comparison and funding-gap tracking (ready for API wiring).
- **Rsbuild** + **React 19** + **TypeScript** + **MUI v7** + **Redux Toolkit** + **React Router v7** frontend with the v3 editorial design, collapsible sidebar, and live integration with the read-only financial and spending-conversation APIs.

## Screens & Navigation

The desktop app uses a **collapsible left sidebar** (open by default at `248px`, collapsing to a `72px` icon-only rail with hover tooltips) and an independently scrolling main canvas. On mobile, it collapses into a slide-out drawer.

Sidebar sections:
- **Brand mark + `+ New`** button to start a fresh conversation in Ask Preksha.
- **Navigation:** `Home`, `Ask Preksha`, `Explore`, and `Profile` (no separate `Transactions` route).
- **Recent:** Scrollable in-memory chat history for the active persona; clicking a thread reopens it in Ask Preksha.
- **Footer controls:** Language selector (`Auto` or explicit language selection) and persona switcher (`Ananya Rao` / `Ramesh Sharma`) displaying the active account balance.

| Route | Screen | Live API data | Preview / local UI |
| --- | --- | --- | --- |
| `/` | **Home** | User name, available balance, prior-month income/expenses/net cash flow, upcoming obligations, and recent account transactions table | Centered eye hero composer, starter prompts, `Foresight by Preksha` highlights, and `Something to think about` card |
| `/ask` | **Ask Preksha** | Live `POST /api/users/{id}/conversation-turns` chat with Sarvam planning, date resolution and shared query results, computed totals, and localized narration; scrollable chat history | Voice input button (backend Saaras adapter verified via smoke script, browser mic UI pending); chat history stays in browser memory |
| `/explore` | **Explore** | Reads active user name, balance, and monthly expenditure from `FinancialDataProvider` | Interactive Look Ahead (salaried career break), Irregular Income timeline (delayed client payment `20th` vs. `27th` toggle), and Look Back (historical food-delivery slider) simulation curves |
| `/profile` | **Profile** | User contact details, country, ordered language preferences, accounts, and latest dated balance snapshots | Persona switcher, local language selection, and AI/privacy disclosure |

### Screen Previews (v3 Design)

#### Home Overview
![Home Overview](docs/screenshots/home.png)

#### Ask Preksha
![Ask Preksha](docs/screenshots/ask-preksha.png)

#### Explore — Look Ahead (Salaried Career Break)
![Explore Look Ahead](docs/screenshots/explore-look-ahead.png)

#### Explore — Irregular Income & Funding Gap
![Explore Irregular Income](docs/screenshots/explore-irregular-income.png)

#### Explore — Look Back (Historical Backtesting)
![Explore Look Back](docs/screenshots/explore-look-back.png)

## What the App & AI Can Do Today

### Connected & working
- **Multilingual recorded-spending Q&A:** Ask questions like *"How much did I spend on groceries last month?"*, *"mere kharche kitne the pichle mahine?"*, or *"food delivery in March 2026"*.
- **Direct conversational replies:** Handles greetings, capability questions, and general financial concepts without querying the database.
- **Clarification & honest scoping:** Requests missing parameters instead of guessing or fabricating numbers.
- **Language handling:** `Auto` mode matches the user's latest message language and script (falling back to recent context and profile preference). Explicit selection covers **English**, **Hinglish** (romanized Hindi), and **10 Indian languages** supported by the selected Sarvam models.
- **Server-enforced date & math correctness:** Sarvam never computes dates or money. Python resolves dates (`resolve_date_range`), compiles and runs scoped SQLAlchemy queries, and fills numeric placeholders into the narration template with validation and localized fallback templates.
- **Bounded reliability:** Malformed or invalid planner output gets at most one repair attempt before failing cleanly without executing financial tools.

### Supported Languages

| Language | Native Label | Code / Locale | Script Style |
| --- | --- | --- | --- |
| English | English | `en-IN` | Native |
| Hindi | हिन्दी | `hi-IN` | Native |
| Hinglish | Hinglish | `hi-IN` | Romanized |
| Bengali | বাংলা | `bn-IN` | Native |
| Gujarati | ગુજરાતી | `gu-IN` | Native |
| Kannada | ಕನ್ನಡ | `kn-IN` | Native |
| Malayalam | മലയാളം | `ml-IN` | Native |
| Marathi | मराठी | `mr-IN` | Native |
| Odia | ଓଡ଼ିଆ | `od-IN` | Native |
| Punjabi | ਪੰਜਾਬੀ | `pa-IN` | Native |
| Tamil | தமிழ் | `ta-IN` | Native |
| Telugu | తెలుగు | `te-IN` | Native |

In addition to explicit selection, **Auto** mode automatically matches the language and script of your latest message (falling back to recent conversation history and profile preference).

### Built in backend, not yet wired to UI/AI
- **Daily cash-flow simulation engine** (`backend/app/services/cash_flow.py`): single-account baseline vs. scenario comparison with funding-gap start, duration, recovery date, and peak shortfall.
- **Sarvam speech adapters** (`backend/app/providers/sarvam.py`): `saaras:v4` transcription and `bulbul:v3` TTS verified via the explicit `scripts/smoke_sarvam.py` check.

### Planned next
- Browser voice recording/editing with Saaras and optional Bulbul spoken replies.
- API endpoints connecting stored transactions/planned flows to the daily cash-flow simulator and Explore/Look Back views.
- Persistent saved chat threads in PostgreSQL.
- Bounded AI strategy-discovery loop for Explore.
- Full UI string localization (i18next).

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

April starting cash is an explicit 12000 INR assumption, independent of March closing cash of 11000 INR. The synthetic reference date is April 1, 2026. All amounts are integer paise. No overdraft or late fee is assumed.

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

Home and Profile fetch these basic records through the existing frontend /api proxy. They use the dataset reference date 2026-04-01, showing March's actuals and April's schedule. Monetary values stay in paise on the API and convert to rupees for display. Ramesh is the default. Seed the optional spending dataset to populate Ananya; profiles without stored records show a missing-data state. Role labels and portraits remain frontend presentation metadata.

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

For March 2026, the verified results are groceries 1700 INR gross minus 150 INR refunds = 1550 INR net, food delivery 1400 INR gross minus 100 INR refunds = 1300 INR net, and transport 1580 INR net.

All 39 tests passed with PREKSHA_DB=preksha_test. The spending service is ready for review. The AI tool wrapper, registry and conversational endpoint are the next separately approved increment.

## Dataset presentation

The repository records remain fictional and use realistic profile, account, merchant and transaction labels. Contact emails use the reserved example.com domain. The application-wide disclaimer is maintained by Adithya. Individual data rows and repeated UI badges carry ordinary labels.

Seed either dataset with scripts.seed_data. Existing IDs, categories, dates and monetary amounts were preserved during the label refresh. March groceries and food-delivery totals remain 1550 INR and 1300 INR net.

## First connected spending conversation

Ask Preksha now calls POST /api/users/{user_id}/conversation-turns. Select Ananya, then ask how much you spent on groceries or food delivery in March 2026. March totals are 1550 INR and 1300 INR net respectively. Normal chat requests use today's India date; reference_date is optional for explicit test/reporting contexts.

The request contains text, language, script_style, reference_date, optional account_ids and up to ten recent user/assistant messages. Server-side scope establishes user identity. Every referenced account must belong to that user.

Sarvam produces a validated spending action or clarification. Python resolves last_month and this_month, then executes exactly one registered spending_summary tool. That tool delegates to the existing spending service in a short database session. A second model call produces a localized explanation template. Financial placeholders are filled from computed values, with a fixed allowlist and literal-number checks. Each stage uses a distinct structured-output schema name.

The conversation endpoint returns HTTP 200 for valid turns. Inspect the JSON `status` field.

| Status | Meaning |
| --- | --- |
| `answered` | The response contains a direct answer or computed results. |
| `clarification` | The user needs to resolve ambiguity. No new financial lookup ran. |
| `no_data` | The query succeeded without matching records. This does not establish zero spending. |
| `unsupported` | The requested operation is outside the current capability set. |

Predefined grouping and total pills use a validated catalogue action and retain the originating filters. If no period is supplied, a fresh financial lookup defaults to year to date. Conflicting ungrounded dates receive one repair attempt, then a clarification. Narration failures preserve computed results using fallback text.

Invalid requests use 422 and missing users or accounts use 404. Invalid upstream responses after recovery use 502, unavailable or rate-limited providers use 503 and timeouts use 504.

The UI starts with empty per-person conversations, supports loading/errors, prevents duplicate sends and aborts requests on profile changes, New or unmount. Conversation history remains in browser memory. The right panel shows a spending summary rather than a projection for this path. Dates and amounts are sourced from the response.

Response-language choices cover the ten Indian languages shared by our selected Sarvam products plus English. Hinglish selects Hindi with romanized style. Application-wide text localization remains a separate todo.

Verification completed with 67 backend tests against preksha_test, frontend TypeScript, and an isolated production build. Live checks exercised grocery interpretation/tool/narration and a complete browser food-delivery turn with generated narration. Browser New/reset passed. Live testing also exposed action-field ambiguity and escaped placeholders; schemas, stage names and rendering were corrected with regression tests.

Run the backend from backend with uv run uvicorn main:app --reload --loop db:event_loop. The existing frontend proxy forwards /api requests. Ordinary pytest uses mocked model responses and makes no paid calls.

## Conversation date resolution

Normal chat omits reference_date and the backend defaults to the current date in Asia/Kolkata. Last month means the previous complete calendar month; this month means month-to-date. Named months use a calendar_month action with validated month and optional year, and Python computes the boundaries. An omitted year selects the most recent occurrence of that month. Explicit dates override periods carried in conversation history.

Only actual stored entries within the selected interval contribute. A month without matching entries returns zero recorded spending. The current datasets contain March 2026 spending, so last month under today's clock may legitimately have no entries. Home/Profile still show their separately dated April 1, 2026 overview context.

Conversation responses expose reference_date. Ask clears the previous result when a new question is submitted and shows a pending state, so a previous month's card is not presented as the new answer.

Date regression verification passed with 73 backend tests and frontend TypeScript. Two live interpretation checks after March history resolved January 2026 to zero and March 2026 groceries to 1550 INR.


## Conversational replies and response language

All application model instructions live in backend/app/prompts.py, including personality, language policy, planning, narration and smoke-test prompts. The personality is warm, concise and honest about currently connected capabilities.

The planner can respond directly to greetings, capability questions and general financial concepts. Such replies do not query spending. Missing lookup parameters trigger clarification. Recorded-spending requests still run the validated spending tool.

Conversation requests accept language_mode, defaulting to auto. Auto follows the latest message's language and script, using recent conversation and the profile preference for language-neutral follow-ups. Selecting a language in the header switches to selected mode. Auto - Match my message restores automatic selection. An explicit response-language request in the message takes priority. Application text translation remains separate.

The provider-facing plan uses a simple object, then Python selects and validates a strict action contract before execution. Strict schemas explicitly require nullable fields and use content-derived names. Malformed interpretation produces a 502 response. Native-script narration is checked before display and uses a localized fallback when generation fails validation. Monetary values always come from computed placeholders.

Verification includes mocked regression coverage for direct replies, language selection, all eleven localized fallback templates, incorrect English narration, invalid actions and provider JSON failures. Live checks exercised English capability replies, Hindi selection and Malayalam interpretation/narration. Malayalam narration used the localized fallback when the generated template omitted the required period. Live coverage does not establish equal response quality across every supported language.


## Total recorded spending

The spending contracts now accept category: null to mean all expense categories. resolved_categories is also null for this unfiltered scope. Specific category and group requests keep their existing behavior. SQL omits the category predicate for total spending, so untagged expenses and expense labels outside the conversational category catalogue are included. Supporting evidence preserves their original labels.

The same account ownership, date and currency constraints still apply. Only expense records contribute. Debits count as purchases, credits as refunds, and income/transfers are excluded. The UI labels unfiltered results Total spending.

A general spending question with a period does not require category clarification. For example, "mere kharche kitne the pichle mahine?" uses all categories and the previous complete calendar month. Relative dates continue to follow the current India date. Live checks returned 200 both for the current-date empty interval and March 2027, where Ramesh's total was 1250000 paise (INR 12,500). Existing grocery and delivery regression checks passed.


## Interpretation validation and bounded repair

A relative period is authoritative for date resolution. The provider-facing adapter discards incidental model-supplied dates for last_month and this_month before constructing the strict executable action. Python computes the actual boundaries. Custom-date validation remains strict.

Malformed, truncated or invalid planning output receives at most one repair request before any tool executes. A valid first interpretation needs no repair call. Timeouts and provider availability errors are not retried through this mechanism. Both failed attempts return a service error without executing a financial tool. Rejection logs record attempt and validation locations/types without raw user messages or model replies.

Verified with 106 backend tests and three live requests against the running API: the exact reported Hinglish question, the repeated question with history, and a populated March period. All returned 200. The latter returned Ramesh's total of 1250000 paise.


## Central calendar module

backend/app/dates.py owns the India-time clock, validated DateQuery contract, labels and inclusive DateRange resolution. Both spending conversations and overview calculations delegate to it. Sarvam selects date semantics and never supplies computed relative boundaries.

Supported periods include today/yesterday/tomorrow; this/last/next week, month, quarter, year and Indian financial year; named calendar month/quarter/year; last/next N days, weeks, months, quarters or years; and explicit custom ranges. Labels also accept spaces, common to-date aliases (MTD/QTD/YTD), previous-period aliases and fiscal-year wording.

Calendar policy:
- Weeks start Monday. Calendar quarters are Jan-Mar, Apr-Jun, Jul-Sep and Oct-Dec.
- Current periods run from their start through the reference date. Previous and next periods are complete.
- Indian financial years run April-March. Current financial year is to-date.
- Last N days includes the reference date. Next N days starts tomorrow. Last/next N larger units are complete calendar periods.
- Named periods cover their whole interval. An unqualified month/quarter uses its most recent occurrence.
- Named-period year_reference supports this_year, last_year, next_year, explicit and most_recent. Relative year labels ignore incidental numeric model years. Explicit requires year.
- All start/end dates are inclusive. Invalid required parameters and calendar overflow are rejected.

For April this year, the plan carries period=calendar_month, month=4, year_reference=this_year and year=null. Given reference_date=2026-12-26, Python resolves 2026-04-01 through 2026-04-30. For a whole current calendar year use calendar_year with year_reference=this_year; this_year by itself means year-to-date.

Home/Profile no longer force 2027-04-01. They fetch the overview's backend default date, use its as_of for account/transaction requests, and pass the same date into chat. Explicit backend reference/as_of parameters remain available for reproducible tests and reports.

The seeded history and balance snapshots are dated February/March 2026. Scheduled flows span March and April 2026.

Verification passed with 209 backend tests, frontend TypeScript and live API checks for April/March this year and last quarter. The returned ranges were April 2026, March 2026 and July-September 2026, and the default overview date was 2026-12-26.


## Date resolution tool

The registry now exposes resolve_date_range via backend/app/tools/dates.py. Its input schema is the shared DateQuery, and its result contains period, reference_date, start_date, end_date and timezone. ToolContext supplies the application reference date; model arguments cannot override it.

The current bounded planner supplies date labels in its spending plan. Execution is enforced as resolve_date_range followed by spending_summary, then narration. This is the existing structured-plan executor, not an unrestricted model-driven loop. Resolving dates adds no model call or database access. Greetings, capabilities and conceptual replies skip both tools.

The date tool wraps app/dates.py. Direct application consumers such as overview calculations continue using that same deterministic module. Date rules are not duplicated inside the tool.

217 backend tests passed, including tool order, context-injection rejection, date failure stopping financial queries, and direct replies skipping tools. The running API also returned April 1-30, 2026 for April this year with reference_date=2026-12-26.


## Voice input

Ask Preksha has a Speak control. Grant microphone access, record a question, press Stop recording, review the transcript in the existing question field, then Send. Recording stops automatically after 25 seconds. Localhost or HTTPS is required for browser microphone access.

The browser sends WebM, Ogg or MP4 audio to POST /api/transcriptions. The backend also accepts WAV, limits uploads to 5 MiB and uses the application-owned Saaras v4 adapter. Auto mode requests automatic spoken-language detection. A selected language is passed as a hint, and Hinglish requests romanized transcription. The edited text uses the existing conversation endpoint and retains its history, selected profile and report rendering.

Audio is sent to Sarvam for transcription. The UI displays this beside the microphone. The endpoint processes recordings in memory. New, profile changes and unmount stop microphone tracks and cancel pending uploads. Permission, unsupported-browser, transcription and empty-audio errors are displayed locally.

The 25-second browser limit leaves margin under the documented 30-second REST limit. Supported formats and language detection are described at https://docs.sarvam.ai/api-reference/speech-to-text/transcribe.

Verification passed with 233 backend tests, frontend TypeScript and an isolated production build. A live in-memory generated English clip transcribed through the endpoint and produced the existing category report with 2183000 paise net spending. Physical microphone permission/capture and accent accuracy need local browser testing.


## KPI cards and visualizations

See the [generated visualization catalogue](docs/VISUALIZATIONS.md) for supported keys and parameters. For example, ask for spending by category, then ask to show it as a pie chart or a donut. Display-only turns use the previous result ID to reuse the same breakdown.

Financial responses now include execution with typed context, metrics and datasets, plus an ordered components selection. Money is integer paise, percentages are finite decimal strings, dates are ISO strings and counts/durations are integers. Unavailable metrics carry null and a reason. Execution records whether results are observed, projected or hypothetical.

Python chooses the primary spending visuals from the plan and the computed result. Category and payment channel comparisons default to a single bar chart. Chronological monthly trends default to a line chart. Single points can use a table, and empty results omit assets. The narrator can supply localized labels for matching components. Invalid references or a failed narration cannot remove a primary visual. The frontend uses the same component registry in chat and Assets.

For grouped reports, the narrator receives the measure, dimension, placeholder names and component references. Python inserts the computed total and, when applicable, the leading group and its value. Ties omit the leader and negative groups suppress percentage shares. A rejected template falls back to a summary of the same verified facts.

The registry supports KPI cards, daily cash flow, baseline/scenario comparison, commitments timelines and grouped tables/bar/line charts. KPI cards use application lavender/ivory with sage or terracotta status accents. Daily charts share the zero threshold and include terracotta deficit highlights. Amounts and dates use Intl formatting with the response locale. Narrator component labels can be localized. Some static legend/status labels still use English pending application-text localization.

Spending summaries and financial reports are connected to the new envelope in conversation. Pure simulation, overview and commitments adapters reuse the existing calculation/domain results. Simulation and commitments visualizations have been browser-tested with calculated engine results. Connecting those results to new conversational simulation/overview tools is a subsequent increment.

Verification included 250 backend tests, frontend TypeScript and an isolated production build. A live Sarvam check covered category planning and narration. Browser checks with a simulated narration timeout verified the category chart and exact amounts in chat and Assets, including the mobile chat layout.

## Current local financial dataset

The development database contains Ravi Kumar, Meera Nair, Asha Patil and Harpreet Kaur from `preksha_dataset/preksha_finances.json`. The file covers 27 December 2025 through 26 December 2026, with 90 days of future planned flows. The source folder is excluded by the current `.gitignore`.

To replace the local development data again from the repository root, run `uv run --directory backend python -m scripts.seed_data --file ../preksha_dataset/preksha_finances.json --replace`. Replacement deletes existing users and their related records in one transaction. It refuses a database other than local `preksha`. Run `python preksha_dataset/validate_dataset.py` before importing a regenerated file.
