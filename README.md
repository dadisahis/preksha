# Preksha

**Financial foresight, in your language.**

**Live app:** [preksha-ui.onrender.com](https://preksha-ui.onrender.com/)

Preksha is a conversational financial decision simulator for people in India.
It helps you understand your recorded money history, test possible decisions,
and compare what could happen next. Ask in text or voice, or explore scenarios
suggested from your financial activity.

Preksha is a decision-support tool, not a bank or an autonomous money manager.
It does not change your recorded transactions or make financial decisions for
you.

## Tech stack and hosting

- **Frontend:** React and TypeScript, with Material UI, Redux Toolkit, and
  i18next; built with Rsbuild.
- **Backend:** Python and FastAPI, with Pydantic for API contracts and async
  SQLAlchemy/Alembic for database access and migrations.
- **Database:** PostgreSQL hosted on Neon.
- **Deployment:** The frontend and backend are hosted on Render.

![Preksha Home with balances, AI-suggested scenarios, and question ideas](readme-assets/home-overview.png)

## What problem does Preksha solve?

Transaction lists can show what already happened, but they do not always help
answer the next question:

- Could I manage if my salary or a client payment arrived late?
- How has my spending changed over the last few months?
- What if I reduced food delivery or another flexible expense?
- Can I fit a planned purchase around upcoming bills and EMIs?
- Which options might help me avoid a cash shortfall?

Preksha uses recorded transactions and explicit scenario assumptions to answer
these questions. It separates hypothetical events from the original ledger and
shows the assumptions and limitations behind its results.

## Ask Preksha

Ask by text or voice. Preksha finds the relevant financial history and
calculations, then explains the results. Simple questions use a direct report.
Answers can include a summary, chart or table, calculated highlights, and
suggested follow-ups. “What Preksha checked” shows the evidence, filters, and
limitations behind an answer.

Ask Preksha can help with:

- Spending, income, refunds, and transaction totals or breakdowns
- Trends and comparisons across days, months, categories, merchants, and accounts
- Savings rate, fixed versus variable spending, and cash runway
- Historical what-ifs, such as reducing an eligible expense category
- Questions about saved transaction tags
- Upcoming commitments and future decisions, with missing assumptions confirmed
  in the guided Look Ahead form

For example:

```text
How much did I spend on food delivery last month?
Compare my spending this month with last month.
What did I spend on @junk-food?
What if my client payment arrived ten days late?
```

Reports can use KPI cards, charts, or tables; switching views does not change
the calculated data. For voice input, review the transcription before sending.

![Ask Preksha conversation from question to answer](readme-assets/ask-preksha-screen-video.gif)

| Account breakdown | Monthly trend |
| --- | --- |
| ![Ask Preksha account spending](readme-assets/ask-account-breakdown.png) | ![Ask Preksha monthly spending trend](readme-assets/ask-preksha-trend-answer.png) |
| Compare spending across accounts and inspect chart or table views. | Follow category spending over time with highlights and follow-up prompts. |

![Switch between chart and table views for a calculated answer](readme-assets/answer-kpi-chart-change.gif)

| Evidence and assumptions | Conversational follow-up |
| --- | --- |
| ![Evidence, filters, and assumptions used for an answer](readme-assets/evidence-and-assumptions.png) | ![Ask Preksha follow-up conversation](readme-assets/ask-conversational-followup.png) |
| See the report period, filters, matching history, and limitations. | Refine the question without starting a new conversation. |

Connected questions can combine current spendable cash with completed months of
spending to estimate a cash runway. The estimate depends on available balances,
history, and confirmed assumptions; it is not a forecast or guarantee. For
future cash flow, Look Ahead covers 1–60 days and asks you to confirm expected
income, obligations, and other events.

![Ask Preksha estimating cash runway from spending and upcoming commitments](readme-assets/cash-runway-answer.png)

## Explore scenarios

Explore brings historical and future experiments together. AI suggestions are
proposals to investigate, not guaranteed outcomes. You review the assumptions
before a calculation runs.

![AI-suggested scenarios based on recorded spending](readme-assets/explore-recommendations.png)

### Look Back

Replay a supported change against recorded history, using the same account,
period, and opening balance for the baseline and hypothetical comparison.
Suggestions can highlight flexible spending such as food delivery, dining out,
or shopping. You can adjust the category, period, and reduction percentage.
Recorded obligations are protected, and postponing an expense is not presented
as a realized saving.

![Configure and review a Look Back spending scenario](readme-assets/explore-look-back-test-scenario.gif)

### Look Ahead

Compare dated expected cash flows over a guided 1–60 day horizon. The shared
daily cash-flow engine calculates balances and funding gaps for the baseline and
the scenario. Suggested experiments may include:

- Delaying expected income
- Postponing a planned purchase
- Pausing a subscription
- Reducing flexible spending
- Exploring a cash buffer

The form asks you to review or enter the relevant dates, amounts, account,
starting balance, and future income and obligations. The user confirms the
inputs before running the scenario; the AI does not supply financial results.

![Set up a Look Ahead cash-flow scenario](readme-assets/explore-look-ahead-scenario.gif)

## Transaction Management

The Transactions workspace helps you find and organize recorded entries across
accounts. You can search and filter transactions, update categories, and apply
custom tags without changing a transaction's recorded date, amount, or account.

Create a tag with a name and an optional description. Description keywords can
help match tag-specific questions in Ask Preksha. For example, a tag described
with “idli, dosa” can help answer “What did I spend on dosa?” when matching
transactions have that tag.

![Ask Preksha answering a question about tagged spending](readme-assets/tag-aware-answer.png)

![Transaction Management with account balances, filters, and tags](readme-assets/transaction-management-latest.png)

![Create a custom tag with an optional description](readme-assets/optional-tag-description.png)

You can also upload a bank statement PDF for extraction and review. Extracted
rows can be checked and edited, possible duplicates are surfaced, and selected
rows are added only after you choose an existing account and approve them.

![Upload and review statement transactions before approval](readme-assets/upload-statement-ai-gen-category.gif)

## Supported languages

Ask Preksha supports:

- English
- Hindi
- Hinglish
- Bengali
- Gujarati
- Kannada
- Malayalam
- Marathi
- Odia
- Punjabi
- Tamil
- Telugu

In Auto mode, Ask Preksha responds in the language and script of the question
when translation is available. You can also request another supported language
directly. Voice transcription and optional spoken replies are available through
Sarvam services.

![Ask Preksha answering in Hindi](readme-assets/hindi-answer.png)

![Ask Preksha responding in Malayalam](readme-assets/preksha-malayalam-response.gif)

## Sarvam products and how Preksha uses them

Sarvam powers language, voice, planning, and document extraction. It does not
calculate financial results; validated application code runs the reports and
cash-flow simulations.

| Sarvam product or model | How Preksha uses it |
| --- | --- |
| **Saaras v4** | Transcribes a spoken question into editable text. The user reviews the transcript before sending it to Ask Preksha. |
| **Mayura v1** | Translates questions into English for the planning pipeline, then translates answers and related labels back to the requested language and script. Preksha checks that translated figures match the verified answer. |
| **Sarvam 105B** | Handles structured language extraction, response interpretation, and narration of calculated results. |
| **Sarvam Token Factory — GLM-5.3 Flash** | Plans supported question/tool paths and extracts date scope by default. It selects what the app should calculate; it does not calculate the financial result. |
| **Sarvam Document AI** | Extracts transaction rows and suggested categories from uploaded bank-statement PDFs. Users review and approve rows before they enter the ledger. |
| **Bulbul v3** | Produces an optional spoken version of an answer when the user selects Listen. |

## Demo personas and synthetic data

The demo has four fictional users with different account structures and income
patterns. Their profiles help demonstrate how Preksha handles salaried,
gig-based, small-business, and home-business finances. All names, accounts,
balances, transactions, and planned events are synthetic; no real bank
statements or personal financial records are included.

### Ravi Kumar

29, gig delivery worker in Delhi NCR. Profile language order: Hindi, then
English.

- **Accounts:** SBI Savings Account, Cash wallet, Two-wheeler loan.
- **Data:** Variable platform payouts and delayed settlements; fuel, bike
  maintenance, loan payments, family support, household costs, and medical
  expenses. Includes low-cash periods and future repair or purchase scenarios.

### Meera Nair

28, salaried software professional in Bengaluru. Profile language order:
Malayalam, English, then Kannada.

- **Accounts:** HDFC Salary Account, SBI Emergency Savings, ICICI Credit Card,
  Zerodha Investment Account, EPF Account, SBI Fixed Deposit.
- **Data:** Salary and bonus income; rent, utilities, groceries, food delivery
  and other discretionary spending; card purchases and repayments, investment
  contributions, savings, refunds, and planned purchases.

### Asha Patil

43, kirana store owner in Pune. Profile language order: Marathi, Hindi, then
English.

- **Accounts:** Kirana Current Account, Personal Savings Account, Shop and
  household cash, Shop working capital loan.
- **Data:** Daily cash and UPI sales, customer credit (“khata”) collections,
  wholesale inventory, working-capital borrowing, mixed household expenses,
  school fees, seasonal changes, late collections, and shop repairs.

### Harpreet Kaur

35, home bakery owner in Ludhiana. Profile language order: Punjabi, Hindi, then
English.

- **Accounts:** Home Bakery Savings Account, Bakery and home cash, Household
  Savings Account.
- **Data:** Order advances and final customer payments, ingredients and
  packaging costs, cancellations and returned advances, seasonal demand, late
  or unpaid receipts, household costs, school fees, and equipment purchases.

The fixture contains **16 accounts**, **6,562 ledger entries**, **224 balance
snapshots**, and **2,339 planned cash flows** (1,512 historical expected flows
and 827 future plans). It covers one year of recorded synthetic history and 90
days of anticipated flows, in INR. Planned flows are assumptions, not observed
transactions; account balances are dated snapshots, not live balances.

## How it works

- **AI helps interpret and explain.** It can identify the question, suggest
  supported experiments, and present findings in the user's language.
- **Deterministic application code calculates money results.** Scenario inputs
  are validated, then the same cash-flow and comparison logic is used to
  calculate balances, spending totals, and funding gaps.
- **You stay in control.** The app shows assumptions and limitations, keeps
  hypothetical results separate from recorded history, and never initiates
  payments.

Preksha is not investment, tax, or credit-product advice, and its scenarios are
not promises of future outcomes.
