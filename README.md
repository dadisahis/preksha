# Preksha

**Financial foresight, in your language.** Ask about your spending by text or voice, check the records behind an answer, and switch between charts without repeating your question.

[Watch the V1 demo (MP4, 2 min 8 sec)](docs/preksha-demo.mp4) · [Read the timed script](docs/demo-script.md) · [Browse the language gallery](#language-gallery) · [Run locally](#local-setup)

[![Preksha V1 · Financial foresight, in your language](readme-assets/preksha-cover.png)](docs/preksha-demo.mp4)

## Four financial questions behind the numbers

The V1 video follows four fictional users through 2026. It pairs app answers in English, Hindi and Malayalam with **ledger analysis** cards calculated for the walkthrough. These cards explain the numbers and are separate from the current chat UI.

| User and question | What the records show |
| --- | --- |
| **Ravi Kumar** · Delivery worker, Delhi NCR · [How much of my earnings went to fuel?](readme-assets/fuel.png) | ₹75,399 went to fuel. That’s 24% of spending and 22% of gig income. [September’s deficit](readme-assets/ravi-analysis.png) had another driver, a ₹22,500 medical payment. |
| **Meera Nair** · Salaried professional, Bengaluru · [Was March typical?](readme-assets/ml.png) | A ₹42,600 laptop pushed spending to ₹94,877. [Without that purchase](readme-assets/meera-analysis.png), March was ₹1,810 below the January–November median. |
| **Asha Patil** · Kirana owner, Pune · [Why did record sales leave so little cash?](readme-assets/asha.png) | Inventory accounted for 79% of recorded spending. [October’s ₹19,223 deficit became a ₹23,081 surplus in November](readme-assets/stock-analysis.png) as stock purchases fell ₹41,948. |
| **Harpreet Kaur** · Home baker, Ludhiana · [Was my most expensive month a bad one?](readme-assets/harpreet.png) | November brought ₹90,550 in sales against ₹58,482 spent. [Her ₹32,068 surplus](readme-assets/bakery-analysis.png) was the largest of the eleven complete months. It includes household expenses. |

**Available now**: historical spending-reduction experiments in Explore, with personalized suggestions, editable assumptions, daily balance replay and a synchronized Ask Preksha panel. Future projections remain in development.

**Planned** · Replay spending decisions and test future cash flow against delayed income or changed expenses.

![Ravi's Home dashboard showing available balance, income, expenditure, cash flow and commitments](readme-assets/home.png)

## Four people, four questions

The December 2026 walkthrough uses fictional Indian financial histories. All four people use the same reporting tools. The questions below link to full-size answers.

| Person | Question | What the records show |
| --- | --- | --- |
| Ravi Kumar · delivery worker in Delhi NCR | [इस साल मैंने पेट्रोल पर कितना खर्च किया?](readme-assets/fuel.png) | Fuel cost ₹75,399, about 24% of his ₹3,13,556 in recorded spending. |
| Meera Nair · salaried software professional in Bengaluru | [മാസം തിരിച്ചുള്ള ചെലവ് കാണിക്കൂ](readme-assets/ml.png) | March was her highest spending month at ₹94,877. |
| Asha Patil · kirana store owner in Pune | [पेमेंट पद्धतीनुसार खर्च दाखवा](readme-assets/mr.png) | NEFT accounted for ₹13,65,719, or 71.3% of her spending. |
| Harpreet Kaur · home bakery owner in Ludhiana | [ਕੁੱਲ ਖਰਚਾ ਦਿਖਾਓ](readme-assets/pa.png) | ₹4,67,291 of purchases less ₹1,250 of refunds left ₹4,66,041 in net spending. |

![Ravi's Home dashboard showing balance, income, spending and cash flow](readme-assets/home.png)

### Reading the dashboard

On 27 December, Ravi had **₹16,662 available** across bank and cash accounts. In November, he received **₹37,780** and spent **₹25,890**. The **₹9,990 net cash flow** measures all money entering and leaving those accounts. Transfers outside that set affect cash flow even though they are excluded from spending.

## Language gallery

Ask Preksha offers English, ten Indian languages and Hinglish (Hindi in Latin script). [Auto](readme-assets/languages.png) tries to match the latest message. Choose a language in the sidebar to set a preference. The app shell and some chart labels remain in English.

Select a screenshot to inspect the full question, reply and figures. These examples use the 2026 ledger through 27 December. The date scope shown in each answer determines which entries it includes.

| **English** · `en-IN` | **Hindi** · `hi-IN` |
| --- | --- |
| Show my spending by category as a pie chart | कुल खर्च दिखाओ |
| [![English answer for Ravi](readme-assets/en.png)](readme-assets/en.png) | [![Hindi answer for Ravi](readme-assets/hi.png)](readme-assets/hi.png) |

| **Hinglish** · `hi-IN` | **Bengali** · `bn-IN` |
| --- | --- |
| Kul kharcha dikhao | বিভাগ অনুযায়ী খরচ দেখাও |
| [![Hinglish answer for Ravi](readme-assets/hinglish.png)](readme-assets/hinglish.png) | [![Bengali answer for Asha](readme-assets/bn.png)](readme-assets/bn.png) |

| **Gujarati** · `gu-IN` | **Kannada** · `kn-IN` |
| --- | --- |
| માસિક ખર્ચ બતાવો | ಒಟ್ಟು ವೆಚ್ಚ ತೋರಿಸಿ |
| [![Gujarati answer for Harpreet](readme-assets/gu.png)](readme-assets/gu.png) | [![Kannada answer for Meera](readme-assets/kn.png)](readme-assets/kn.png) |

| **Malayalam** · `ml-IN` | **Marathi** · `mr-IN` |
| --- | --- |
| മാസം തിരിച്ചുള്ള ചെലവ് കാണിക്കൂ | पेमेंट पद्धतीनुसार खर्च दाखवा |
| [![Malayalam answer for Meera](readme-assets/ml.png)](readme-assets/ml.png) | [![Marathi answer for Asha](readme-assets/mr.png)](readme-assets/mr.png) |

| **Odia** · `od-IN` | **Punjabi** · `pa-IN` |
| --- | --- |
| ଦେୟ ପଦ୍ଧତି ଅନୁସାରେ ଖର୍ଚ୍ଚ ଦେଖାନ୍ତୁ | ਕੁੱਲ ਖਰਚਾ ਦਿਖਾਓ |
| [![Odia answer for Ravi](readme-assets/od.png)](readme-assets/od.png) | [![Punjabi answer for Harpreet](readme-assets/pa.png)](readme-assets/pa.png) |

| **Tamil** · `ta-IN` | **Telugu** · `te-IN` |
| --- | --- |
| வகை வாரியாக செலவைக் காட்டு | చెల్లింపు పద్ధతి ప్రకారం ఖర్చు చూపించు |
| [![Tamil answer for Meera](readme-assets/ta.png)](readme-assets/ta.png) | [![Telugu answer for Asha](readme-assets/te.png)](readme-assets/te.png) |

## From a question to a chart

Open [Ask Preksha](readme-assets/welcome.png) and ask “Show my spending by category as a pie chart”. Use the chart controls to compare shares or inspect exact amounts. **Assets** keeps results together within the conversation. **What Preksha checked** shows the scope, checks and assumptions.

| Donut · spending shares | Table · amounts by category |
| --- | --- |
| ![Ravi's donut chart](readme-assets/donut.png) | ![Ravi's category table](readme-assets/table.png) |
| **Assets · reopen a result** | **Evidence · check a total** |
| ![Assets panel beside the answer](readme-assets/assets.png) | ![Hindi KPI with verification steps expanded](readme-assets/checks.png) |

[See Harpreet’s profile and language preferences](readme-assets/profile.png)

**Capture notes.** The walkthrough combines browser footage and screenshots using saved Sarvam answers and built-in reports with fallback wording. The English voice-over is synthetic. Screens show text input. Free-form questions can still produce an incorrect filter, date or label. Check the displayed scope before relying on a total.

## What works today

- **Home** reads recorded balances, monthly income, spending, cash flow, upcoming obligations and recent transactions from PostgreSQL.
- **Ask Preksha** accepts text or a recording of up to 25 seconds. Saaras v4 transcribes voice for review. Sarvam 105B handles language and period interpretation, direct replies and narration. GLM-5.3 Flash through Sarvam Token Factory V2 plans structured queries and repairs. Python resolves dates, validates tool arguments and calculates every financial value in integer paise. See the [query guide](docs/FINANCIAL_QUERIES.md) and [visualization catalogue](docs/VISUALIZATIONS.md).
- **Explore** provides evidence-led historical spending experiments. The [context-aware Look Back workspace](docs/LOOK_BACK.md) edits expense categories, percentage reductions, inclusive periods and accounts, with optional daily balance replay and funding-gap analysis.
- **Explore recommendations** ground a small set of Look Back proposals in the active user's recent eligible spending. GLM-5.3 Flash through Sarvam Token Factory proposes categories and editable percentages; the server supplies the recorded totals and account scope and the deterministic Look Back engine performs the comparison.
- **Transaction Management** searches and filters ledger activity across accounts, exposes category and custom-tag editing, paginates transactions, and shares the same transaction table with Home.
- **Statement imports** accept PDF bank statements up to 20 MB. Sarvam Document AI extracts draft transaction rows in a queued background job. Users review dates, amounts, kinds, categories, descriptions and tags, check possible duplicates, select an existing account and approve only ready rows.
- **Profile** switches the active fictional person and shows accounts and language preferences. Recent conversations stay in browser memory.
- Future Look Ahead projections, saved scenarios and the wider strategy-discovery agent remain planned rather than assumed as implemented.

### Latest screens

| Transaction Management | Statement import review |
| --- | --- |
| ![Transaction Management screen](readme-assets/transactions-management.png) | ![Statement import review screen](readme-assets/statement-review.png) |
| Account cards, server-side search and filters, transaction counts and paginated rows. | PDF extraction status, institution/account matching, duplicate checks and editable draft rows. |

| Explore scenarios | Look Back workspace |
| --- | --- |
| ![Explore scenarios screen](readme-assets/explore-scenarios.png) | ![Look Back workspace screen](readme-assets/look-back-workspace.png) |
| Personalized Look Back and Look Ahead cards from a small recommendation set. | Executed historical comparison, daily replay, funding gaps, monthly reductions and contextual Ask Preksha. |

Preksha is a Save More Money hackathon project built with FastAPI, async SQLAlchemy, Alembic, PostgreSQL, React, TypeScript, Rsbuild, MUI and Redux Toolkit.

## Local setup

Install Python 3.11+, uv, Node.js with npm and Docker Desktop. Run commands from the repository root unless a directory change is shown.

Create backend/.env containing POSTGRES_PASSWORD with a local password of your choice. Keep the existing file if already configured. Git ignores this file. PostgreSQL initializes credentials and databases on the first start of its data volume.

Start the database.

```powershell
docker compose --env-file backend/.env up -d --wait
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

See [How Preksha calculates financial results](docs/FINANCIAL_MATH.md) for formulas, rounding rules, balance checks and worked examples.

The entry point is simulate in backend/app/services/cash_flow.py. SimulationInput in backend/app/schemas/simulation.py carries an account ID, historical/future mode, inclusive dates, starting available cash, dated events and event edits.

An event has a stable UUID, date, income, expense or other inflow/outflow direction, positive integer paise, label and observed/anticipated source. A change references an existing event and changes its date, amount or both. Zeroing an amount omits that event's cash effect. Delaying an event beyond the selected horizon removes its effect from that horizon while retaining the applied change in the result.

Historical inputs require observed events. Future inputs require anticipated events and support up to 60 inclusive days. Historical replay can cover longer periods. Input events must belong to the selected baseline period and account. The Look Back service verifies ownership of the selected accounts.

Results include both daily timelines, funding gaps, the ending balance difference and applied edits. A gap records its start, last shortfall day, recovery date, duration and peak amount. Recovery is absent when the gap continues beyond the horizon.

Opening cash applies immediately before the first day. Calculations net all movements at end of day, so same-day income can cover that day's payments. A negative balance represents cumulative unmet funding requirements. It does not determine which specific obligations were actually paid. Gaps stop at zero or a positive balance. Calculations currently assume no interest, penalties or intraday ordering. Recurring rules must eventually expand into dated occurrences before calculation.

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

| Task | Default | Status |
| --- | --- | --- |
| Voice transcription | Saaras v4 | Connected |
| Language and period extraction, direct replies and narration | Sarvam 105B | Connected |
| Planning and planner repairs | GLM-5.3 Flash via Sarvam Token Factory V2 | Connected |
| PDF statement extraction | Sarvam Document AI | Adapter connected; live end-to-end review pending |
| Date resolution, scoped queries and financial calculations | Python and PostgreSQL | Connected |
| Spoken answers | Bulbul v3 | Backend adapter only |

FastAPI sends the planning stage to GLM, including straightforward typed financial questions. Supported preset pills can skip planning. The app has no separate complexity classifier. See the [planner benchmark](backend/evals/PLANNER_COMPARISON.md).

**Sarvam Token Factory usage.** Planning and recommendation actions use GLM-5.3 Flash through Sarvam Token Factory V2. The provider receives scoped category and account context, while recorded totals, dates and account ownership remain application-owned. Preksha validates every proposed action before the deterministic Look Back or reporting service can run.

**Sarvam Document AI usage.** Statement upload creates a user-scoped import job and a queued background extraction task. The PDF is submitted with the import ID as an idempotency key; the stored PDF bytes are deleted after provider acceptance. Document AI responses are normalized into draft rows with date, amount, kind, category, description, confidence and source-page fields. A process restart can resume polling. Preksha's review and approval flow remains separate from the financial calculation engine.

To override the planner, set `SARVAM_PLANNER_MODEL` in backend/.env and restart the backend. An absent setting uses `glm5.3-flash`. An explicitly empty `SARVAM_PLANNER_MODEL=` restores the original Sarvam 105B V1 planner.

Set SARVAM_API_KEY in backend/.env or process environment. Database and provider clients are created during FastAPI lifespan and closed on shutdown. An absent Sarvam key leaves the gateway unavailable while allowing database-only work.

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

Home and Profile fetch the current profile through the frontend API proxy. The four profiles in this tour require the [current dataset](#current-local-financial-dataset). Older March/April fixtures below are for isolated tests.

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

Ask Preksha calls `POST /api/users/{user_id}/conversation-turns`. Normal chat requests use the current date in India. Tests can supply an explicit reference date.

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


### Environment files

The backend reads backend/.env for database credentials, SARVAM_API_KEY and the optional SARVAM_PLANNER_MODEL. The planner evaluation and smoke scripts read the same file. Process environment variables take precedence.

The frontend reads frontend/.env. Set PUBLIC_API_URL=http://127.0.0.1:8000 for the local backend, or leave it empty to use same-origin /api requests. Financial, audio, chat and Look Back requests use one API helper. Restart the frontend after changing its build-time environment. Never place service keys or database credentials in PUBLIC_ variables.

Docker Compose takes its password from backend/.env when started with the --env-file command above. Existing PostgreSQL volume credentials are retained.


### Context-aware Explore

Manual scenario controls and the Ask Preksha side panel share the latest executed scenario. Edit assumptions by form or conversation, compare spending and daily balances, and inspect funding gaps and calculation evidence. Revision checks protect newer results from late responses. The chat answer includes editable assumptions, comparison cards and Open Simulation. Scenarios remain temporary.

[Explore screenshot](readme-assets/explore-context.png) ? [Look Back chat screenshot](readme-assets/look-back-chat.png)

## Personalized Explore entry point

Open Explore to see a small set of proposed experiments grounded in the active user's last six completed months. GLM Flash through Sarvam Token Factory chooses among supported categories and proposes an editable percentage; the server supplies recorded totals and account scope. Try this scenario executes the existing deterministic Look Back engine. You can also describe an experiment by text or reviewed Saaras transcription.

![Personalized Explore suggestions](readme-assets/explore-landing.png)

The workspace keeps the recorded/hypothetical comparison visible. AI can choose supporting KPI cards and charts from the shared visualization registry, referencing only Python-calculated metrics and datasets. Assumptions, account details and changed purchases remain available. The assistant supports follow-up edits, scenario explanations, expand/collapse and optional Bulbul playback.

![Explore comparison and contextual assistant](readme-assets/explore-personalized.png)

Supported experiments currently reduce food delivery, dining out or discretionary spending. Suggestions are proposals, not previously validated savings or an optimization result. Accounts without eligible category history get an empty state. Provider outages use labeled data-based suggestions and calculated views. Look Ahead, one-off purchase transformations and persisted saved scenarios are still pending.
