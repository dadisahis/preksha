# Preksha

**Financial foresight, in your language.**

Preksha is a multilingual conversational financial decision simulator for Indian
consumers. It helps people understand where their money went and explore what
could happen under different income or spending decisions.

The app combines recorded financial history, transparent what-if scenarios,
conversational explanations and regional-language voice and text support.

![Preksha cover](readme-assets/preksha-cover.png)

## Why Preksha

Bank statements and transaction lists explain the past, but they do not make the
next decision easy. People need to answer questions such as:

- Could I handle a ten-day salary or client-payment delay?
- How much did I spend on food delivery or fuel?
- Would reducing discretionary spending improve my cash position?
- Which past purchase or household cost created a funding gap?
- Can I afford a purchase without missing an EMI or school fee?

Preksha answers with recorded account data and deterministic calculations.
Hypothetical scenarios remain separate from observed transactions, and original
ledger entries are never changed.

## Core capabilities

### Ask Preksha

Ask about spending, income, cash flow, categories, account balances and past
financial decisions by text or voice.

Ask Preksha can provide **totals, breakdowns, trends, comparisons, explanations,
cash-flow analysis and what-if results**.

Examples of total and category questions:

```text
How much did I spend on food delivery last month?
Show my spending by category as a pie chart.
What were my total purchases last quarter?
How much did I spend on fuel this year?
Show my refunds and net spending for March.
```

Examples of trend and period questions:

```text
How did my monthly spending change over the last six months?
Is my income becoming more or less steady?
Which month had the highest spending?
Show the trend in groceries for the last year.
Compare this month with the previous month.
```

Examples of comparison questions:

```text
Did I spend more on groceries or dining out last month?
Which category took the largest share of my spending?
How did my income compare with expenses in April?
Compare fuel spending with food delivery spending.
Which account had the highest spending?
```

Examples of cash-flow and balance questions:

```text
Could I handle a ten-day salary delay?
What happened on the days with the lowest balance?
Which obligations are coming up?
Show my recorded cash flow for this month.
Were there any funding gaps in the last quarter?
How much cash remained after my largest payments?
```

Examples of what-if and decision questions:

```text
What if I spent 20 percent less on food delivery?
What if a client payment arrived ten days late?
What if I postponed a nonessential purchase?
What if I increased my spending limit for groceries?
How could a spending reduction affect my cash balance?
```

Ask Preksha can return KPI cards, pie and donut charts, bar and table breakdowns,
monthly or daily line charts, recorded-versus-hypothetical comparisons and
funding-gap timelines. Answers include the relevant date scope, assumptions and
calculated evidence.

| Account breakdown | Monthly trend |
| --- | --- |
| ![Ask Preksha account spending](readme-assets/ask-account-breakdown.png) | ![Ask Preksha monthly trend](readme-assets/ask-monthly-trend.png) |
| The answer compares net spending by account and exposes chart and table views. | The answer plots net spending across months and keeps follow-up questions nearby. |

| Verified trend analysis | Conversational follow-up |
| --- | --- |
| ![Ask Preksha trend with evidence](readme-assets/ask-trend-and-checks.png) | ![Ask Preksha follow-up conversation](readme-assets/ask-conversational-followup.png) |
| Food-delivery analysis shows the report period, matching history, filters and assumptions. | Follow-up questions refine category, period or what-if assumptions without starting over. |

Ask Preksha can refine an answer in a follow-up conversation without changing
the user's original ledger.

For connected questions such as spending, cash available and career-break
runway, the planner can now request an ordered set of scoped reads and a
deterministic calculation in one turn. The answer displays the verified report
widgets together. Runway uses current bank/cash balance and a complete-month
spending rate; recorded period savings remain a separate measure. A break
planned for next year is conditional on the balance and expenses at its actual
start, which are not known from today's ledger. Sarvam identifies the response
language and script; GLM-5.3 interprets historical date scope by default.

### Explore, Look Back and Look Ahead

Explore supports evidence-led historical comparisons and guided future
cash-flow decisions.

Look Back accepts any supported expense category, including subscriptions and
travel, with an optional exact merchant filter. The comparison preserves recorded
entries and protects linked obligations that disallow reduction. Explore's
automatic suggestions draw from a smaller set of flexible spending categories;
they are proposals, not evidence that a subscription was used or unnecessary.

Users can:

- Choose an expense category
- Set a spending reduction percentage
- Select a date period and account
- Compare recorded spending with hypothetical spending
- Replay a scenario through a daily account balance
- Inspect funding gaps, monthly reductions and changed transactions
- Edit assumptions and run the comparison again

Example scenarios:

- Cut food delivery spending by 30 percent
- Reduce dining-out spending over three months
- Compare a smaller subscription bill for one merchant
- Check whether a 15 percent reduction avoids a historical cash gap

The calculation engine computes the same result for Explore, direct questions and
scenario follow-ups. Sarvam can interpret or explain the scenario, but it does not
invent financial results.

| Explore scenario workspace | Home dashboard |
| --- | --- |
| ![Look Back dining-out scenario](readme-assets/look-back-dining-out.png) | ![Preksha Home dashboard](readme-assets/home-dashboard.png) |
| Editable category, reduction, period and replay account with recorded-versus-hypothetical results. | Recorded balances and cash flow, plus scenario and question cards for continuing the conversation. |

Look Ahead is available from Explore as a guided 1–60 day comparison. Select one
INR bank or cash account, confirm its available balance, review remaining dated
income and obligations, and add any missing expected flows. Then add a trip cost
or another hypothetical event, or change the date or amount of an expected flow
(for example, delayed income or a paused subscription). The same daily cash-flow
engine returns baseline and decision balances, lowest balances and funding gaps.
If today's recorded balance is missing or stale, the user must supply the opening
amount. Unlisted future flows are excluded; a subscription's actual usage cannot
be inferred from bank transactions. Look Ahead currently uses an explicit form.
After selecting the Look Ahead filter, a free-text question is carried into that
form for the user to fill in missing amounts and dates.

### Transaction Management

The Transactions workspace lets users search, filter and organize their ledger.

Users can:

- Search merchant names, descriptions, categories and references
- Filter by account, transaction kind, category, tag or date
- Browse transactions in paginated results
- Create custom tags
- Add or change category and tags on existing transactions
- Preserve the recorded date, amount and account

Example:

```text
Find food delivery transactions for last month.
Tag a group of purchases as work-related.
Change a merchant's category to groceries.
```

![Transaction Management](readme-assets/transactions-management.png)

### Statement Import and Review

Users can upload a bank statement PDF and review extracted transactions before
anything is added to the ledger.

The flow is:

1. Upload a PDF statement of up to 20 MB
2. Extract transactions in a queued background job
3. Review or edit dates, amounts, transaction kinds and categories
4. Add custom tags
5. Check possible duplicate transactions
6. Choose the existing bank or card account
7. Approve selected ready rows

Review rows are paginated. The compact edit form includes income categories such
as Salary and Client payment, and approval takes place beside the existing-account
selector after review. A detected statement account may suggest an existing bank
account; the user confirms the destination before approved rows enter the ledger.

PDF bytes are deleted after the provider accepts the import job. Observed balance
snapshots are not overwritten or automatically reconstructed.

![Statement review](readme-assets/statement-review.png)

## Sarvam products

Preksha uses different Sarvam capabilities for different jobs:

| Product | Use in Preksha |
| --- | --- |
| **Saaras v4** | Converts text or 25-second browser recordings into an editable transcript |
| **Sarvam 105B** | Extracts language and date information, generates direct replies and narrates computed results |
| **Sarvam Token Factory — GLM-5.3 Flash** | Plans structured questions and Explore recommendations |
| **Sarvam Document AI** | Extracts transaction drafts from uploaded bank statement PDFs |
| **Bulbul v3** | Generates optional spoken replies; the backend adapter is connected |

Sarvam does not perform money calculations or create financial facts. Preksha
validates model output before running scoped financial tools. Token Factory
recommendations are proposals, and Document AI extraction always requires user
review.

## Languages

Preksha supports:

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

Users can use **Auto** to match the latest message or explicitly choose a response
language. The app shell and some chart labels remain partly in English.

| English | Hindi |
| --- | --- |
| ![English answer](readme-assets/en.png) | ![Hindi answer](readme-assets/hi.png) |

| Malayalam | Tamil |
| --- | --- |
| ![Malayalam answer](readme-assets/ml.png) | ![Tamil answer](readme-assets/ta.png) |

## Financial safeguards

- Recorded transactions and hypothetical changes are kept separate
- Calculations use integer paise or exact decimal arithmetic
- Historical and scenario comparisons use the same account, period and opening
  balance
- End-of-day netting and inclusive dates are used for daily replay
- Negative balances represent unmet funding requirements
- Imports never modify existing transaction dates, amounts or accounts
- Scenario results show assumptions and limitations rather than guaranteed outcomes

## Current demo personas

| Persona | Example decisions |
| --- | --- |
| Ravi Kumar, gig delivery worker | Fuel trends, late payments and spending reductions |
| Meera Nair, salaried professional | Food delivery, dining, groceries and salary-delay scenarios |
| Asha Patil, kirana store owner | Customer receipts, inventory costs and uneven cash flow |
| Harpreet Kaur, home bakery owner | Customer receipts, household costs and school-fee planning |
