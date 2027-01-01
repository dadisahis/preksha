# Preksha todo

## Launch video

- [x] Render a 100-second first cut from the supplied script and available Preksha assets.
- [ ] Replace stills with fresh R1–R9 screen recordings, including Highlights, tags and a completed Look Ahead result.
- [ ] Add narration and soft instrumental WAVs, rerender with audio, and review the launch master.

## Tag scope in AI chat

- [x] Pass the latest answer's scope, including tags, through Ask and Explore chat follow-ups.
- [x] Show read-only tag pills by the chart title and omit empty follow-up rows.
- [x] Check tag scope through chat history restoration and chart changes with focused tests.
- [ ] Review a tagged answer and its follow-up in the running app.

## Capability documentation

- [x] Update README for Ask Preksha question families, Explore suggestions and tag-based history search.
- [ ] Review the documented question examples in the running app, including a tag keyword and a guided future scenario.

## Conversation answer highlights

- [x] Render optional backend highlights after answer results in assistant cards.
- [x] Preserve highlights in speech, chart changes and restored threads.
- [x] Add translated heading and focused frontend tests.
- [ ] Visually review the answer card at a narrow width, with and without a chart.

## Home scenario loading

- [x] Track Explore recommendation loading separately from financial data loading.
- [x] Show compact design-system skeletons inside the Home scenarios card while suggestions load.
- [ ] Visually review the Home loading and empty states in the running app.

## Custom tag descriptions

- [x] Add an optional tag description to the transaction-management form.
- [x] Persist nullable descriptions through the API and database migration.
- [x] Style the dialog using the transaction form fields and product surfaces.
- [x] Add literal tag-name and comma-separated description-keyword matching for historical Ask Preksha net-spending reports (currently uncommitted).
- [ ] Review tag question behavior in the running app and run its focused tests when requested.

## Connected Ask Preksha investigation (current increment)

- [x] Add a bounded ordered plan of financial reads, a cash snapshot and deterministic runway arithmetic.
- [x] Collate the task results into one grounded answer with widgets and visible checks.
- [x] Keep language/script extraction on Sarvam, route date-scope extraction to GLM-5.3, and distinguish decision dates from historical filters.
- [ ] Review the career-break conversation with Adithya in a running app; confirm date interpretation, numeric result and language.
- [x] Replace the fixed Look Ahead starter cards with AI-proposed future ideas based on scoped planned flows and eligible history.
- [ ] Run requested tests and any approved live model checks. No tests or paid calls were run in this increment.
- [x] Auto-submit text questions handed from Home after StrictMode's effect replay; keep ordinary Ask page visits draft-only.

## Generic Explore and Look Ahead (current increment)

- [x] Expand custom Look Back to all canonical expense categories and an optional exact merchant filter.
- [x] Gather recommendation evidence in one scoped read and include suitable categories such as subscriptions and travel.
- [x] Add a read-only Look Ahead endpoint using one account, remaining planned flows, confirmed manual expectations, scenario events and typed event changes.
- [x] Show baseline and scenario daily cash, minima, and funding gaps in a guided Explore workspace.
- [x] Replace fixed future cards with scoped AI-suggested Look Ahead scenarios; validate kind, horizon and parameters.
- [x] Mix Look Back and Look Ahead cards in one Explore grid and keep filters as view controls.
- [x] Preserve shared recommendation requests across React StrictMode cleanup and suppress AbortError warnings.
- [x] Add i18next setup and locale metadata for the twelve supported response languages.
- [x] Localize Explore static labels and AI recommendation titles; pass Hindi script style and selected locale to the provider.
- [ ] Review a Goa trip, income break and subscription pause in the running app with Adithya.
- [ ] Add conversational Look Ahead interpretation and scenario follow-ups after the guided inputs and result contract are reviewed.
- [x] Prefill the Look Ahead form from chat look_ahead_draft and route explore_runway follow-ups to the draft-aware form.
- [x] Format percentage execution metrics as percentages and add a dedicated no_data spending state.
- [ ] Verify backend service/API and browser behavior when Adithya requests tests; no tests were run in this increment.

## Loading states

- [x] Add warm ivory/lavender skeleton cards for Explore scenarios, metrics, chart widgets, insight cards and transaction rows.
- [x] Replace Explore recommendation spinner with scenario card skeletons.
- [x] Add Home, Profile and Explore page loading skeleton layouts.
- [x] Add the branded initial workspace loader and route transition progress bar.
- [x] Keep workspace loading transparent over the page gradient and reuse it while opening a saved simulation.
- [ ] Choose and implement the final Ask Preksha chat thinking loader after reviewing options; no streaming API is used.

## Current: report follow-ups and Auto response language

- [x] Remove the sidebar language selector and Profile's manual response-language override; keep Auto as the response mode.
- [x] Document Sarvam Translate (Mayura v1) and preserve exact saved `@` tag mentions through translation.
- [x] On failed answer translation, try the native-language route and reject a mismatched-language answer.
- [ ] Review English, Hindi, Hinglish, Tamil and Malayalam questions in the running app after live provider approval.
- [x] Preserve report measure, grouping and filters when a follow-up supplies only a new period.
- [x] Return report scope metadata to the frontend for the next turn.
- [x] In Auto mode, default an unrecognized Latin-script first message to English rather than the profile preference.
- [x] Add mocked regression cases for both behaviors.
- [ ] Rerun the consolidated backend, PostgreSQL integration and frontend verification pass after the final scope-path adjustment.
- [ ] Decide whether any live AI evals are needed; these require a bounded paid-call approval.

## Conversational personality and language

- [x] Centralize model prompts and personality in backend/app/prompts.py.
- [x] Route greetings, capabilities and general financial concepts to direct replies.
- [x] Match each new question's language automatically; remove manual language selection.
- [x] Carry the interpreted language into narration and localized fallbacks.
- [x] Reject English-only narration when native-script output is requested.
- [x] Simplify the provider plan and validate each executable action separately.
- [x] Return a service error for malformed model JSON.
- [ ] Review conversation tone and capability descriptions together.
- [ ] Evaluate all ten Indian languages and Hinglish with native speakers and a small multilingual fixture.


Maintain this checklist after each agreed increment. Preserve the collaborative agreement in AGENTS.md. Both synthetic personas use the same services.

## Priority: first AI happy path

Adithya reviews the proposed increment, asks questions and explicitly approves before implementation. The agent describes the intended files, contracts, behavior and verification first. Review each completed increment before moving to the next.

Target question: how much did I spend on groceries or food delivery last month? Transactions are pre-tagged for the POC. Automatic transaction classification is deferred.

- [x] Agree on and implement the canonical category catalogue and spending-summary contract.
- [x] Add separate pre-tagged Ananya fixtures for groceries, food delivery, transport and medicine; reconcile snapshots and preserve Ramesh scenarios.
- [x] Build a user-scoped spending aggregate over categories, account scope and inclusive dates.
- [x] Verify gross/refund/net totals, transfer exclusion, empty results, dates, evidence caps and account scope in tests.
- [ ] Review the spending service, fixture and verified results together before the tool increment.
- [x] Wrap the service in one spending-summary tool and a minimal validated registry.
- [x] Add validated Sarvam spending/clarification actions and grounded narration.
- [x] Connect Ask Preksha to POST conversation-turns and structured spending cards.
- [x] Verify clarification, validation, scope, provider errors and narration fallback with mocks and PostgreSQL.
- [x] Verify live Sarvam grocery analysis and a browser food-delivery turn, plus New/reset behavior.
- [ ] Review the first connected text happy path together.
- [ ] Resume historical funding-gap explanation and simulation after this first happy path.

Category metadata is supplied by the seed/data source. Query interpretation may map natural-language requests to existing canonical categories. Category assignment to transactions is assumed complete for this increment.

## Data presentation

- [x] Use realistic fictional user, account, merchant, description and reference values.
- [x] Refresh the stored fixture records while preserving IDs, dates, tags and amounts.
- [x] Remove repeated per-record and UI demo/synthetic labels; Adithya owns the app-wide disclaimer.
- [x] Rename the seed command to scripts.seed_data and update imports.

## Conversation date correctness

- [x] Remove the fixed chat reference date and use the current India date by default.
- [x] Resolve named calendar months and optional years through typed actions.
- [x] Verify different-month queries after March history and return zero for empty intervals.
- [x] Clear stale result panels during new requests and errors.
- [x] Pass 73 backend tests, TypeScript and targeted live planner checks.

## Localization after the first AI happy path

- [ ] Use i18next and react-i18next for application text.
- [ ] Support Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil and Telugu, plus English.
- [ ] Use a shared language catalogue with explicit provider-code mappings where needed.
- [ ] Keep application locale and conversation language separately configurable, with a shared initial preference.
- [x] Support ten Indian response languages, English and Hinglish style through automatic question-language detection.
- [ ] Localize application text through i18next/react-i18next.
- [ ] Add local translation resources, English fallback, plurals and interpolation.
- [ ] Format INR values and dates using the selected locale.
- [ ] Treat Hinglish as a conversational style and preserve financial context across language changes.

## Completed

- [x] Establish the product vision for a personalized simulation, historical replay and multilingual conversation across income profiles.
- [x] Initialize Git and create the initial scaffold commit.
- [x] Install Python dependencies with uv and frontend dependencies with npm, including lockfiles.
- [x] Configure Docker Compose with persistent PostgreSQL storage and separate development and test databases.
- [x] Verify database access from Python and connect through pgAdmin.
- [x] Set up SQLAlchemy ORM, Alembic and a request-scoped session dependency for FastAPI.
- [x] Create users, accounts, account_balances, ledger_entries, chats and messages.
- [x] Expand users with email, phone, country, ordered language preferences and timestamps.
- [x] Apply migrations to both databases. Verify initial migration rollback on the test database and check ORM/schema alignment.
- [x] Exercise user persistence and selected database constraints through rolled-back PostgreSQL checks.

The latest development revision is 21f03c4e7b0b. Backend and frontend dependencies are installed. The FastAPI entry point exists. The frontend uses Rsbuild/React; Home and Profile fetch stored data. Conversation and simulation API wiring is pending. Database checks so far used manual scripts. Pure simulation tests now run with pytest.


## First engine increment

- [x] Update the product scope and README for shared simulation across income profiles.
- [x] Define validated dated-event inputs and explicit scenario changes.
- [x] Implement single-account daily baseline and scenario calculations.
- [x] Identify funding-gap dates, duration, recovery and peak shortfall.
- [x] Test delayed customer income and an unpaid salary occurrence using the same service.
- [x] Test historical purchase removal, input preservation, validation and horizon behavior.
- [x] Run the complete current unit suite. 13 tests passed.
- [ ] Review the contract and examples together.

## March/April financial-data increment

- [x] Add planned cash flows with scheduled dates and change-eligibility fields.
- [x] Add ledger payment channels, references, descriptions and same-account settlement links.
- [x] Add account institution/currency metadata and cash-account support.
- [x] Distinguish actual settlement history from historical due-date funding requirements.
- [x] Create the synthetic Indian dataset with UPI, a bank account, loan and principal/interest EMI split.
- [x] Verify all four MVP calculations, including both purchase alternatives.
- [x] Test migration rollback on preksha_test and apply revision 21f03c4e7b0b to both databases.
- [x] Seed 21 records in preksha and verify repeatable, atomic seed behavior.
- [x] Pass 25 tests including PostgreSQL integrity checks.
- [ ] Review the new models, dataset and results together.
- [x] Implement scoped financial-data repositories and history GET endpoints.
- [ ] Implement the general simulation baseline adapter and simulation endpoint.

The acceptance tests construct inputs from this known fixture. General settlement reconciliation, conversational interpretation, language switching and saved follow-up state remain pending.

## Next shared increment

- [ ] Agree on recurrence dates, month-end handling and how observed payments replace anticipated occurrences.
- [ ] Split ownership. Suggested Adithya owns recurrence expansion, agent owns fixtures and tests after agreeing on the interface.
- [x] Persist individual scheduled flows and links to actual settlements.
- [ ] Decide recurring-rule and saved-scenario persistence.
- [x] Add the scheduled-flow and transaction metadata migration with PostgreSQL tests.
- [ ] Seed realistic dated synthetic histories for the salaried and self-employed personas.
- [ ] Reconcile starting cash to observed balance snapshots without double counting history.

## Basic read API and UI integration

- [x] Add async, user-scoped GET APIs for profiles, accounts, balance history, ledger and scheduled flows.
- [x] Add read-only overview totals with explicit dates and settlement reconciliation.
- [x] Cover validation, missing users, account ownership, pagination, as-of balances and partial settlement with tests.
- [x] Connect Home/Profile to stored data through the frontend proxy with loading/error/retry states.
- [x] Render actual account snapshots, transactions, contact data and language preferences.
- [x] Use the fixture's April 1, 2027 reference date and default to the seeded Ramesh profile.
- [x] Verify 29 backend tests, frontend typecheck/build, proxy access and headless Home/Profile rendering.
- [x] Seed a separate Ananya spending profile with bank/FD accounts and pre-tagged transactions.
- [ ] Review the read contracts before adding simulation endpoints.

## Backend and simulation

- [x] Organize root backend packages and add main.py as the FastAPI entry point.
- [x] Add async SQLAlchemy sessions and application-owned engine/HTTP client lifecycle.
- [x] Verify concurrent PostgreSQL test sessions, ORM rollback and FastAPI lifespan.
- [x] Expose the validated Look Back endpoint using observed history.
- [ ] Expose future simulation through an API.
- [x] Add Look Back account ownership checks and observed ledger-to-engine mapping.
- [ ] Map anticipated cash flows into future simulation inputs.
- [ ] Expand recurring obligations into dated events.
- [x] Add historical category/percentage reductions with cumulative half-up paise rounding.
- [ ] Add unexpected expenses and income-pattern edits to the scenario contract.
- [ ] Implement conversational scenario refinement and preserve unchanged assumptions.
- [ ] Compare historical replay's ending position with the starting position for a future simulation.
- [x] Add Look Back PostgreSQL service/API regressions with rolled-back fixtures.
- [ ] Add API contact and locale validation.

## Conversation-first interface

- [x] Migrate `frontend/` from Next.js to Rsbuild (React + TypeScript) with MUI, Redux Toolkit, and React Router.
- [x] Build the Home, Ask Preksha, Explore (Look Ahead, Irregular Income, Look Back), and Profile screens from the Stitch designs with synthetic demo data.
- [x] Verify frontend TypeScript typecheck and Rsbuild production build (0.62s).
- [ ] Visually review all screens and mobile breakpoints in the browser.
- [ ] Connect frontend screens to the FastAPI simulation endpoint and real database data.
- [ ] Agree on chat saving and retention.
- [x] Verify current API contracts and add an async Sarvam gateway.
- [x] Live-test sarvam-105b structured extraction, bulbul:v3 synthesis and saaras:v4 transcription using synthetic content.
- [x] Run 18 unit tests with mocked provider calls.
- [ ] Verify model tool-calling behavior and human voice recognition before conversational integration.
- [ ] Interpret typed English/Hindi/Hinglish into validated financial intent.
- [ ] Clarify incomplete dates, amounts, references and assumptions.
- [ ] Use computed values in localized explanations.
- [ ] Add Saaras voice input with editable transcription and hosted-service disclosure.
- [ ] Add Bulbul spoken responses if time permits.

## Demo and verification

- [ ] Rehearse the salaried career/lifestyle decision.
- [ ] Rehearse delayed income, a funding gap and historical spending replay that improves starting cash.
- [ ] Verify clean migration and repeatable seed setup.
- [ ] Document data completeness, dates and calculation assumptions.
- [ ] Review and commit the pending ORM, migrations, simulation and documentation work.

## Deferred beyond the hackathon

Live banking, statement ingestion, comprehensive budgeting, portfolio recommendations, stock-market replay, external economic feeds, automated transactions, on-device inference, production authentication and complex infrastructure.


## Total spending correction

- [x] Accept a null category as all observed expense categories.
- [x] Keep account ownership, dates, currency and income/transfer exclusion intact.
- [x] Include untagged and uncatalogued expense labels without changing records.
- [x] Display Total spending and handle nullable evidence tags.
- [x] Verify the exact reported question, totals/refunds and existing category lookups.
- [x] Pass 99 backend tests and frontend TypeScript.
- [ ] Review automatic romanized-Hindi response style, which live Sarvam still sometimes returns in native script.


## Interpretation robustness

- [x] Normalize incidental model dates for relative periods before executable-action validation.
- [x] Add one bounded repair for invalid/malformed/truncated planning output.
- [x] Prevent tool execution until interpretation passes validation.
- [x] Log safe validation diagnostics and preserve timeout/provider error handling.
- [x] Pass 106 backend tests and live-check fresh/repeated total-spending questions.


## Central date resolution

- [x] Centralize India-time clock and typed date semantics in backend/app/dates.py.
- [x] Resolve current/previous/next day, week, month, quarter, year and financial year.
- [x] Support named periods with symbolic year references, counted periods and explicit ranges.
- [x] Use deterministic date resolution for conversation and overview calculations.
- [x] Remove fixed 2027 dashboard clock and share the overview reference date with chat.
- [x] Pass 209 backend tests, frontend TypeScript and live March/April/quarter checks.
- [ ] Align existing fixture history, balance snapshots and plans to the agreed current reference date.


## Date tool integration

- [x] Register resolve_date_range using the central DateQuery contract.
- [x] Pass the trusted reference date through ToolContext.
- [x] Enforce date resolution before dated spending queries.
- [x] Describe date-tool use in the planner prompt.
- [x] Verify order, context protection, failure handling and direct-reply bypass with 217 backend tests.
- [x] Live-check April this year through the running API.


## Analyst evals

- [x] Version seven conversations and ten turns with fixed reference date.
- [x] Score plans, tool execution, financial results, script and presentation independently.
- [x] Add rollback-only PostgreSQL fixture with multiple purchase months.
- [x] Save live baseline with model/stage traces and reproducibility hashes.
- [x] Test grader regressions offline and document focused run commands.
- [ ] Review baseline failures together before changing planner prompts or routing.


## Dynamic result presentation

- [x] Add typed execution metrics, datasets and context.
- [x] Validate narrator component references against execution facts.
- [x] Connect spending/report narration to KPI and grouped-result selections.
- [x] Add themed KPI cards, daily/comparison charts and commitments renderer.
- [x] Reuse simulation results for KPI/series adapters and preserve postponement semantics.
- [x] Supply spending visuals independently of narration, verify category totals and leader shares, and check the same chart in chat and Assets.
- [x] Share visualization keys across the planner, API and UI. Generate the catalogue and TypeScript types.
- [x] Render pie and donut charts, reuse grouped results for view changes and add multilingual evaluation cases.
- [ ] Review live Sarvam routing for the multilingual-views case after approval.
- [x] Verify 240 backend tests, frontend types/build and browser theme/layout.
- [ ] Connect simulation and commitments adapters to conversational execution tools.
- [ ] Localize static legend and context-status labels through application i18n.

## Chart routing

- [x] Trace screenshot prompts before and after, register render_visualization and cover conflicting plans.
- [x] Remove duplicate total cards on grouped results and add compact formatting and direct chart switching in chat and Assets.

## Four-person financial dataset

- [x] Validate the supplied CSV and JSON records and replace the two development users in one transaction.
- [x] Verify all four users, balances, planned flows and ledger row counts in PostgreSQL.
- [x] Update profile selection and data-backed Home and Explore summaries for the four new users.
- [x] Add direct expense category filters for the new dataset and verify the test suite.
- [ ] Review scenario-specific Explore interactions against the new financial histories before restoring the older prototype views.
- [x] Preserve explicit month filters in grouped spending queries and chart dates. Verify against all four profiles.
- [x] Replace month matching with a validated planner date phrase and a shared year-to-date default.
- [ ] Adithya to check dated and undated questions with live Sarvam.
- [x] Separate language and date extraction from financial planning and verify English clarification with a Hindi profile fallback.
- [x] Add localized follow-up pills, deterministic evidence scores and expandable verification details without streaming.
- [ ] Adithya to review the four-point scoring policy and live multilingual follow-up suggestions.
- [x] Consolidate Ask Preksha history queries behind a metadata-driven SQLAlchemy service. Separate calendar grouping from date selection.
- [ ] Adithya to verify monthly-spending-series and income/savings questions against live Sarvam.
- [ ] Jointly review remaining history questions and comparison semantics before Explore. Defer anomaly detection.
- [x] Handle missing date evidence and route known grouping pills. Distinguish chat outcomes from provider failures in the API.
- [ ] Adithya to check typed and clicked payment-method breakdowns with live Sarvam.
- [x] Preserve structured prompts, restore date clarification and verify ordered planning and stage-specific repairs.
- [x] Expand financial history evals and run the 30-turn suite with a bounded live model budget.
- [ ] Review temporal grouping, period carryover and net vs gross failures together before the next live run.
- [x] Configure per-task reasoning and token budgets and compare against the 30-turn live baseline.
- [x] Agree on distinct date filter and grouping fields and regression cases for category reports versus monthly trends.
- [x] Separate date extraction from report grouping and test grouped filter evidence.
- [x] Agree on historical spending reduction and reuse cash_flow.simulate for Look Back.
- [ ] Deferred reporting issues include dual grouping clarification, date correction flags and monthly narration labels.
- [x] Hide the confidence indicator while keeping verification steps and the API score.
- [x] Document all conversation languages, four profiles and current KPIs with browser captures and narrated demo.
- [x] Refocus V1 video on four user-specific KPI comparisons, opening art and upcoming capabilities.
- [x] Compare four Token Factory planners with fixed extraction and evaluate a shorter prompt.
- [x] Enable GLM Flash planning and compare the full analyst suite with the previous default.
- [ ] Review Hinglish script selection and EMI reply validation failures.
## Look Back first experience

The interactive form runs deterministic Python against the ledger. AI integration is pending.

### Completed

- [x] Agree on the percentage reduction example and per-account refund rule.
- [x] Define and document validated request and result contracts.
- [x] Fetch scoped historical ledger entries and verify account ownership.
- [x] Reduce category net spending across selected accounts with exact paise allocation.
- [x] Preserve refunds, protected commitments and the original ledger.
- [x] Replay one bank or cash account through the shared daily engine.
- [x] Check opening snapshots and reconcile available closing snapshots.
- [x] Return baseline/scenario balances and funding-gap metrics.
- [x] Expose POST /api/users/{user_id}/look-back with input and ownership errors.
- [x] Connect Explore to the real endpoint.
- [x] Add category, percentage, date, account and optional replay-account controls.
- [x] Show spending KPIs, account comparisons, daily charts, monthly details and assumptions.
- [x] Clear stale results on edits and cancel requests on edits or profile changes.
- [x] Verify HTTP/PostgreSQL behavior and browser flows at 30% and 40%, expense-only mode and mobile width.
- [x] Record 371 backend passes, frontend typecheck/build and browser verification.
- [x] Document financial formulas in docs/FINANCIAL_MATH.md and usage in docs/LOOK_BACK.md.

### Remaining for conversational Look Back

- [ ] Review the current UI and result contract together.
- [x] Register a validated Look Back tool that calls the same service.
- [x] Route historical what-if requests through GLM Flash on Token Factory.
- [x] Clarify missing assumptions and validate dates, account scope, category and percentage before execution.
- [x] Narrate computed comparisons with Sarvam 105B in the detected response language.
- [x] Render Look Back comparisons in Ask Preksha and Assets.
- [x] Add the scenario-aware Ask Preksha panel and preserve explicit Explore account selection in its requests.
- [x] Support conversational assumption edits while retaining unchanged parameters.
- [x] Add mocked orchestration tests and dedicated Look Back eval cases.
- [x] Run approved live checks of the complete conversational experience.

### Later increments

- [ ] Add bounded AI investigation and strategy discovery for Explore.
- [ ] Extend scenario operations and model linked credit-card settlements.
- [ ] Connect historical decisions to future cash-flow projections.
- [ ] Design saved goals/runs and simulation confidence as described in the future backlog.

## Future Explore ideas for review

These are backlog candidates outside the current Look Back increment.

- [ ] Let users define a financial goal with a target amount, deadline and starting progress. Allow a one-off simulation without saving a goal.
- [ ] Test a decision against the user's own historical records. Compare actual and hypothetical outcomes, including the effect on progress toward the goal.
- [ ] Let users carry a tested decision into a future projection with editable income, expense and payment assumptions. Show the projected goal gap and any dates when obligations could go unfunded. Keep past results distinct from future estimates.
- [ ] Explain each result with the accounts, dates, input amounts, assumptions, calculation steps and limitations. Show how the baseline changes under the scenario.
- [ ] Design a confidence score for the evidence behind each simulation. Explain how history coverage, balance reconciliation and uncertain assumptions affect it, what would improve it and when evidence is insufficient to score. Avoid presenting it as a probability of reaching the goal.
- [ ] Let users save a goal or an individual simulation run, reopen it later, adjust assumptions and compare a new run with the original. Preserve the original inputs, data date and results. Agree on storage and retention before schema work.


## Context-aware Explore milestones

- [x] Return a typed Look Back simulation artifact with cached executed results.
- [x] Add Open Simulation to chat and restore controls and results in Explore without execution.
- [x] Preserve the originating browser conversation.
- [x] Add dirty assumptions and Reset behavior.
- [x] Verify artifact ownership, cache expiration, matching figures and no execution on handoff.
- [x] Add a collapsible Ask Preksha panel that explains the active executed scenario.
- [x] Introduce shared scenario revisions for manual runs and conversational updates.
- [x] Synchronize controls and results after updates, rejecting stale responses.
- [ ] Extend the workspace to supported future-simulation types when their tools are ready.

- [x] Match the compact Explore workspace and structured Look Back chat answer to the supplied references.
- [x] Apply the shared ivory/lavender gradient across all pages.
- [x] Align API requests and scripts with frontend/.env and backend/.env and correct fixture/generator paths.

## Personalized Explore landing and presentation

- [x] Use scoped recent ledger aggregates to propose supported spending experiments.
- [x] Add the reference-style landing, filters, text/voice input and Try this scenario.
- [x] Use the existing conversation path for custom scenario descriptions and clarification.
- [x] Keep unsupported future scenarios separate with an upcoming state.
- [x] Show empty history and provider fallback states without inventing opportunities.
- [x] Select optional KPIs/views from Python-calculated references in the shared visualization registry.
- [x] Retain required comparison/gap evidence and guard asynchronous metadata by scenario revision.
- [x] Update contextual assistant icons, black user bubbles, expand/collapse and Bulbul Listen/Stop.
- [x] Verify four profiles live, deterministic results, caching, mobile layout and regression tests.
- [ ] Adithya and Codex review suggestions and the updated workspace before choosing the next strategy.
- [ ] Add further transformation types and evidence-led candidate backtesting in a separate agreed increment.

## Ask Preksha welcome and Assets polish

- [x] Hide the chat header on the empty screen and tighten the welcome spacing.
- [x] Describe reporting and historical replay in the welcome subtitle.
- [x] Type/delete the welcome title across English, ten Indian languages and Hinglish, with grapheme-safe animation and reduced-motion support.
- [x] Replace the Assets text toggle with a circular icon button and tooltip.
- [x] Show compact result previews in a white, full-height Assets side panel.
- [x] Add pointer/keyboard resize, expand/restore, close and jump-to-answer behavior.
- [x] Verify desktop/mobile browser behavior without paid calls, TypeScript and production build.

- [x] Replace panel left borders and header drag controls with a centered left-edge resize grip shared by Ask Preksha and Assets.

## Neon development database

- [x] Create and select Neon dev branch for Render development.
- [x] Make SQLAlchemy/Alembic honor DATABASE_URL with local Docker fallback.
- [x] Apply migrations to Neon dev through head.
- [x] Seed and read-verify the MVP fixture row counts.
- [ ] Decide whether to also load spending_finances.json or the richer persona dataset before Render deployment.
- [ ] Configure Render backend DATABASE_URL and verify the deployed read-only APIs.

## Demo AI credit protection

- [x] Limit chat, Saaras transcription, Bulbul speech, Explore recommendations and KPI selection per client address.
- [x] Add a shared process-wide daily cap for paid AI requests.
- [x] Return HTTP 429 with Retry-After and a stable rate_limited code.
- [x] Apply limits before request bodies reach provider routes.
- [ ] Keep one Render backend instance while limits are process-local, or add shared storage before horizontal scaling.
- [ ] Configure production thresholds after observing demo traffic and provider usage.

## Ask Preksha response loader

- [x] Show a compact animated thinking indicator only while the Ask Preksha request is pending.
- [x] Rotate illustrative phrases without implying live backend progress.
- [x] Use English illustrative phrases while Auto is detecting the current question's language.
- [x] Respect reduced motion and expose an accessible response status.
- [ ] Adithya and Codex review the localized thinking indicator in the running chat, including several phrase changes and reduced-motion mode.

## Explore recommendation request deduplication

- [x] Coalesce same-user/date/language recommendation requests and cache successes for five minutes in the browser.
- [x] Keep component cancellation separate from the shared request so StrictMode replay does not send a duplicate.
- [x] Show Retry-After guidance for HTTP 429 while preserving custom scenarios.
- [ ] Verify Explore recommendations in a running frontend/backend and inspect request count.

## Transaction management and statement imports

- [x] Add saved-tag `@` selection to Ask Preksha and exact user-scoped mention matching in chat.
- [ ] Verify a selected-tag Ask answer and period follow-up against the live provider after paid-call approval.

- [x] Add a transaction management page with search, account/kind/category/tag/date filters and pagination.
- [x] Add custom tags and category/tag edits for existing transactions while preserving recorded facts.
- [x] Add a queued PDF import job with Sarvam extraction, short-lived PDF storage and provider polling.
- [x] Review draft rows, correct fields and tags, check duplicates, and approve selected rows into an existing account.
- [x] Add the schema migration and document the flow in HANDOVER.md.
- [x] Apply the migration to the Neon dev database and verify Alembic head.
- [x] Align duplicate preview and approval rules; label observed balance snapshot dates and preserve their values on import.
- [ ] Review a fictional PDF end to end with Sarvam, including the actual extraction response shape.
- [ ] Review the new UI with Adithya; verify bank matching, duplicate handling and the actual provider result shape.
- [x] Align Transactions page cards, filter pills, row icons and badges with the supplied visual reference.
- [x] Share transaction selectors, category labels, account badges and tag pills with statement review.
- [ ] Review desktop and mobile Transactions rendering with Adithya against the screenshot.
- [x] Use current month as the default transaction date range and cap each page at 20 rows.
- [x] Correct account icon variants and font usage; remove merchant-row icons.
- [x] Use 10 transaction rows per page and keep all filters visible with icon-led controls.
- [x] Make All tags the single tag selector and replace bulky MUI selects with compact shared popovers.
- [x] Reuse the centered landing `WorkspaceLoader` for Transactions and statement review loading.

## Home landing cleanup

- [x] Combine overlapping prompt cards while preserving the landing visual design.
- [x] Share the Transactions row/table presentation with Home's five recent transactions.
- [x] Link View all to a date range containing the Home rows, with the ordinary current-month default intact.
- [x] Show meaningful no-history and unavailable-balance states without an extra AI call.
- [ ] Review Home desktop/mobile rendering, keyboard prompt access and View all navigation with Adithya.
- [x] Prefetch Explore recommendations after financial data loads and reuse the existing request cache on Explore.
- [x] Show generated scenarios on Home when available, with a neutral Explore entry point while unavailable.
- [x] Align Home's recent transaction header and table inset with the landing palette.
- [ ] Review Home recommendation fallback, Explore handoff and recent-table styling with Adithya.
- [x] Replace Upcoming obligations with a separate persona-specific Questions to explore card.
- [x] Offer trend, comparison, informative and what-if samples with a local More ideas control.
- [x] Remove prompt links beneath the Home input and use the centered workspace loader instead of the Home skeleton.
- [ ] Review the Home questions, Ask draft handoff and loading state with Adithya.
- [x] Match Questions and Scenarios card widths, gradient, icons and row alignment.
- [ ] Review the paired Home cards on desktop and mobile with Adithya.
- [x] Match More ideas typography and question-card vertical spacing to Scenarios.
- [x] Give Recent transactions the same heading, action, gradient and inset rhythm as the Home cards.
- [ ] Review all three Home cards together, including transaction table typography, with Adithya.
- [x] Increase shared transaction table text and pill sizes for Home and Transactions.
- [ ] Review table readability and narrow-screen scrolling with Adithya.
- [x] Remove the statement-language selector and use the backend's English extraction default.
- [ ] Review the simplified upload page and verify an English PDF extraction when a live provider call is approved.
- [x] Reuse Explore's Listen/Stop control on normal and Look Back answers in Ask Preksha.
- [ ] Review Ask audio controls and verify live Bulbul playback after approval; answers over 1,000 characters remain disabled.
- [x] Paginate statement review rows in the UI at 10 per page while preserving selection across pages.
- [x] Move Approve & add beside account selection and clear review state when the import job changes.
- [ ] Review multi-page selection, responsive approval layout and actual extraction rows with Adithya.
- [x] Place a compact Approve & add button below the account selector in statement review.
- [ ] Check the revised approval card alignment against Adithya's screenshot.
- [x] Replace statement row Edit text with a pencil icon and label the selection column Add.
- [ ] Review statement row actions and checkbox clarity with Adithya.
- [x] Replace blocking frontend load alerts with branded error screens and working retry actions.
- [ ] Review the error screens at desktop and narrow widths, including retry after a transient failure.
