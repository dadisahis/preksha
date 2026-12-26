# Preksha todo

Maintain this checklist after each agreed increment. Preserve the collaborative agreement in AGENTS.md. Both synthetic personas use the same services.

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

The latest development revision was verified as 593ec3eb4c8d. Backend and frontend dependencies are installed. The FastAPI entry point exists. Next.js pages are pending. Database checks so far used manual scripts. Pure simulation tests now run with pytest.


## First engine increment

- [x] Update the product scope and README for shared simulation across income profiles.
- [x] Define validated dated-event inputs and explicit scenario changes.
- [x] Implement single-account daily baseline and scenario calculations.
- [x] Identify funding-gap dates, duration, recovery and peak shortfall.
- [x] Test delayed customer income and an unpaid salary occurrence using the same service.
- [x] Test historical purchase removal, input preservation, validation and horizon behavior.
- [x] Run the complete current unit suite. 13 tests passed.
- [ ] Review the contract and examples together.

## Next shared increment

- [ ] Agree on recurrence dates, month-end handling and how observed payments replace anticipated occurrences.
- [ ] Split ownership. Suggested Adithya owns recurrence expansion, agent owns fixtures and tests after agreeing on the interface.
- [ ] Decide persistence for anticipated events, recurring obligations and saved scenario assumptions.
- [ ] Add only the schema changes required for the agreed behavior, with PostgreSQL integration tests.
- [ ] Seed realistic dated synthetic histories for the salaried and self-employed personas.
- [ ] Reconcile starting cash to observed balance snapshots without double counting history.

## Backend and simulation

- [x] Organize root backend packages and add main.py as the FastAPI entry point.
- [x] Add async SQLAlchemy sessions and application-owned engine/HTTP client lifecycle.
- [x] Verify concurrent PostgreSQL test sessions, ORM rollback and FastAPI lifespan.
- [ ] Implement a validated simulation endpoint after agreeing on data retrieval.
- [ ] Add account ownership checks and database-to-engine event mapping.
- [ ] Expand recurring obligations into dated events.
- [ ] Add convenient historical category/percentage spending changes with an explicit rounding rule.
- [ ] Add unexpected expenses and income-pattern edits to the scenario contract.
- [ ] Implement conversational scenario refinement and preserve unchanged assumptions.
- [ ] Compare historical replay's ending position with the starting position for a future simulation.
- [ ] Add automated PostgreSQL regression tests and isolated fixtures.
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
