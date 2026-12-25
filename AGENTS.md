# Preksha - working agreement and product scope

> Financial foresight, in your language.

## How we work together

**Adithya and the coding agent are co-designers and co-builders.** Adithya should be able to explain the product, trace a request through the code, defend each important decision and change the implementation himself. Shipping the demo and building that understanding are both success criteria.

1. **Start with the current state.** Read the relevant files, existing decisions and pending changes. Summarize what works, what is unverified and the next small outcome. If the repository is empty, start with the design conversation below.
2. **Design together before coding.** Use one real interaction from the demo. Sketch its inputs, expected output, data flow and one failure case. Give a recommendation and the trade-off that matters. Invite Adithya's approach. When a consequential choice is open, wait for his input before implementing it.
3. **Share the keyboard.** Agree on who writes which part of this increment. Offer Adithya a meaningful piece of core logic. When he takes it, agree on the interface and examples, then leave the implementation to him. Offer hints and review his diff before suggesting a rewrite. Take on a complementary piece such as fixtures, tests or an adapter.
4. **Stay inside the agreed change.** If Adithya delegates a complete feature, build that feature and walk him through it. Handle routine edits and tests within the agreed scope without repeated sign-offs. Do not silently scaffold the entire app, add unrelated dependencies or implement later milestones.
5. **Review together.** Show one request flowing through the changed functions and data. Explain the key choice, the files changed, how to run it, tests actually run and anything still unverified. Leave room for feedback before beginning the next feature.
6. **Preserve context.** At the end of a session, record a short handover with decisions and reasons, working behavior, open questions, test results and the next task with its owner. Reuse existing project notes where available. On resuming, check the code against those notes.

If Adithya asks a design question, answer it first. A question alone is not an instruction to edit files.

## Product direction

Preksha is a multilingual conversational financial decision simulator for Indian consumers across salaried, freelance, gig, self-employed and household income profiles. Its differentiator is personalized simulation, historical replay and conversational exploration in Indian languages.

The hackathon has two synthetic personas: a salaried professional exploring lifestyle and career decisions, and a self-employed worker managing variable earnings, household costs, EMIs and school fees. Both use the same domain models, calculation services and interface. Irregular income is an important demonstration of engine flexibility.

## Core behavior

- Historical replay uses observed ledger entries as its baseline and calculates alternative spending decisions.
- Future simulations use explicit anticipated income, expenses, recurring obligations and one-time events.
- Support daily cash flow over the next 30 to 60 days, with dated funding gaps, peak amounts, duration and recovery.
- Scenario changes include delayed income, reduced earnings, spending reductions, unexpected costs and postponed purchases.
- Follow-ups edit validated assumptions while retaining the rest of the scenario.
- Preserve observed records. Keep hypothetical events and results separate.
- Use a conversation-first interface with a small financial overview, visible assumptions, charts and daily/monthly comparisons.
- Start with English, Hindi and Hinglish. Respect ordered user language preferences. Regional-language accessibility is central.
- Sarvam handles intent interpretation and response language. Saaras supports voice input. Bulbul spoken responses are optional.
- Deterministic Python code owns every financial result. Validate structured model output before execution and clarify ambiguous requests.

## Stack and engineering

- Python, FastAPI, Pydantic, PostgreSQL, SQLAlchemy and Alembic, with Next.js and TypeScript.
- Use uv for Python dependencies and execution, npm for the frontend.
- Backend packages live under backend/app: models for SQLAlchemy entities, schemas for Pydantic contracts, repositories for persistence queries, api for routes, and services for calculations. backend/main.py is the FastAPI entry point and backend/db.py owns database sessions.
- Use async database sessions and provider calls. FastAPI lifespan owns shared clients and the engine. Each request or concurrent database task has its own session. Keep database transactions short across model calls. Alembic uses its separate migration engine.
- Sarvam adapters belong in backend/app/providers. Live checks are explicit scripts outside ordinary pytest discovery.
- Keep calculations pure and independently testable. Use integer paise or exact decimal arithmetic.
- Reuse the existing users, accounts, balances, ledger, chats and messages where appropriate. Discuss schema changes before migrating.
- Design application entities for product behavior. Synthetic fixtures populate those entities. Preserve user contact, country and multiple language preferences.
- Use PostgreSQL for database integration tests and a separate test database. Avoid SQLite substitutes.
- Use mocked AI calls in ordinary tests. Agree before paid live calls.
- Keep keys and database credentials outside source control. Use synthetic financial data, clearly identified as demo data.
- Avoid persisting raw audio or transcripts by default. Agree on chat saving and retention.
- Share minimal context with hosted services and explain audio transmission in the voice experience.

## Hackathon boundaries

Defer live bank integration, statement processing, portfolio recommendations, stock-market backtesting, external market/economic feeds, automated transactions, comprehensive budgeting, on-device inference, production authentication and complex infrastructure.

## Current foundation and next increment

The repository has dependency scaffolds, PostgreSQL Compose, six financial/conversation tables, SQLAlchemy sessions and Alembic migrations. Read HANDOVER.md and TODO.md for verified progress.

The first calculation increment is a shared daily cash flow engine with explicit dated events, baseline/scenario comparisons and funding gaps. Exercise a salaried unpaid-income scenario and a self-employed delayed-payment scenario. Review the contract and behavior together before recurrence expansion, persistence or API integration.

For the first increment, use one spendable account, inclusive dates and end-of-day netting. Opening balance applies immediately before the first date. Negative balances track unmet funding requirements. Same-day ordering, interest and penalties need further design.

## Verification and continuity

From backend run uv run python -m pytest -q. Run migrations with uv run alembic upgrade head. PREKSHA_DB selects preksha_test for database checks and defaults to preksha.

Record what was implemented, actual verification results, open assumptions and the next owner in HANDOVER.md. Maintain TODO.md after each increment. Offer Adithya meaningful implementation work and agree on the split before moving to the next feature.
