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

Ask by text or voice. The planner breaks a question into the financial reads and
calculations it needs, then combines their verified results into one answer.
Simple questions use a direct report. Answers can contain a summary, a chart or
table with a view switcher, up to three calculated highlights, and suggested
follow-ups. “What Preksha checked” shows the evidence used and its limits.

The supported question families are:

| Question | What Ask Preksha uses |
| --- | --- |
| Totals and breakdowns | Recorded income, purchases, refunds, net spending, savings (income minus net spending), and transaction counts, grouped by date, category, merchant, account, institution or payment channel |
| Trends and comparisons | Daily, weekly, monthly, quarterly or yearly reports; period comparisons and rankings over available history |
| Financial analysis | Savings rate, fixed versus variable spending, and comparisons between periods |
| Connected questions | An ordered set of scoped reports and calculations, such as current spendable cash, complete-month spending and estimated runway |
| Custom-tag history | Net spending on transactions assigned a saved tag, with optional month, merchant, category or payment-channel breakdowns |
| Historical what-ifs | A validated Look Back percentage reduction for a supported expense category and period, with baseline versus hypothetical results |
| Upcoming obligations and future decisions | Recorded upcoming commitments, or a handoff to the guided Look Ahead form to confirm missing dates, amounts and expected flows |
| General questions | Greetings, product capabilities and general financial concepts without a ledger query |

Examples of totals and breakdowns:

```text
How much did I spend on food delivery last month?
Show my spending by category as a pie chart.
What were my total purchases and refunds last quarter?
How much did I spend on fuel this year?
Show income by account for March.
How many purchases did I make by payment method?
```

Examples of trend and period questions:

```text
Show monthly spending for the last six months.
Which month had the highest spending?
Show the trend in groceries for the last year.
Compare this month with the previous month.
```

Examples of comparison questions:

```text
Did I spend more on groceries or dining out last month?
Which category took the largest share of my spending?
How did my income compare with spending in April?
Compare fuel spending with food delivery spending.
Which account had the highest spending?
```

Examples of analysis and connected questions:

```text
What was my savings rate last quarter?
How much of my spending was fixed versus variable?
What changed in my spending compared with last month?
What were my spending, current cash balance and estimated runway?
```

Examples of cash-flow and balance questions:

```text
What is my current spendable bank and cash balance?
What is my average monthly spending over the last six complete months?
At that rate, how long might my current cash last?
Could I plan a six-month career break? What else would you need to know?
Which recorded obligations are coming up?
```

Examples of what-if and decision questions:

```text
What if I spent 20 percent less on food delivery?
What if I had spent 20 percent less on subscriptions last quarter?
What if I had reduced travel spending by 15 percent last quarter?
What if a client payment arrived ten days late? (opens guided Look Ahead)
Could I afford a trip next month? (confirms cost and dates in Look Ahead)
```

Reports can appear as KPI cards, pie or donut charts, bar or line charts, and
tables. Chart and table views use the same calculated data. Historical scenario
answers can show recorded versus hypothetical cash and funding gaps. Available
history, selected accounts and confirmed assumptions determine what an answer
can support; Preksha asks for missing essentials instead of inventing them.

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

For a connected runway question, the planner reads current bank/cash balance
and completed months of net spending, then application code estimates the
average monthly rate and how many months that balance could cover. It keeps
period savings separate from spendable cash. A future break remains conditional
on the balance, income and costs at its start. The guided Look Ahead simulator
currently covers 1–60 days, so it does not produce a six-month cash-flow
forecast. Sarvam identifies response language and script; GLM-5.3 handles
historical date-scope extraction by default.

### Ask Preksha with custom tags

Create a tag and apply it to transactions on the Transactions page, then type
`@` in the Ask Preksha question box to load the active user's saved tags.
Type more of a name to filter the list, then click a tag or use the arrow keys
and Enter to insert its exact name. Escape closes the list. The picker uses the
existing question text; it adds no request field.

Users can also ask historical questions using an exact tag name without the
picker, or use a keyword from a tag's optional comma-separated description.
For example, a `South Indian` tag described as `idli, dosa` can match “What did
I spend on dosa?” if matching transactions carry that tag.

```text
How much did I spend on @junk-food this year?
Show @south-indian spending by merchant last month.
What did I spend on dosa? (when “dosa” is a description keyword)
Compare @junk-food and @south-indian spending.
What about last month? (keeps the previous tag filter)
```

Tag questions currently report **net spending** on matching tagged entries,
default to this year when no period is supplied, and can break results down by
month, merchant, category or payment channel. Multiple matched tags include
entries carrying any of those tags; each entry is counted once. Tag names and
description keywords are matched literally, so descriptions do not make the
assistant infer unrelated concepts. Hypothetical and future questions go through
the regular scenario planner rather than this historical tag-report path.
An explicit `@` mention takes priority over incidental name or description
matches. A tag must be applied to transactions before it has tagged spending to
report. The picker and local tag routing have been checked; a live provider
answer using a selected tag remains to be verified.

### Explore, Look Back and Look Ahead

Explore offers two paths over the same financial data: **Look Back** replays a
historical change, while **Look Ahead** compares dated future cash flows. Home
and Explore can show AI-proposed scenario cards based on the current user's
eligible history and upcoming commitments. Suggestions are scoped to that user,
date and language, cached briefly, and limited to up to three per path in
Explore. Home previews historical suggestions. Cards may fall back to supported
evidence-based templates if model generation
fails. A suggestion is an invitation to set up or run a scenario, not a tested
outcome or a claim that an expense is unnecessary.

Look Back accepts any supported expense category, including subscriptions and
travel, with an optional exact merchant filter. The comparison preserves recorded
entries and protects linked obligations that disallow reduction. AI suggestions
draw from a smaller set of flexible spending categories with eligible recorded
transactions. Their percentages remain editable.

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

AI-proposed Look Ahead cards use the selected account's recorded balance,
remaining planned flows and eligible history to suggest supported kinds such as
income delay, purchase postponement, subscription pause, spending reduction or
a cash buffer. A card opens the guided setup; the user reviews its dates,
amounts, income and commitments before calculation. The AI proposes a type of
experiment, while the daily cash-flow engine computes the comparison.

### Transaction Management

The Transactions workspace lets users search, filter and organize their ledger.

Users can:

- Search merchant names, descriptions, categories and references
- Filter by account, transaction kind, category, tag or date
- Browse transactions in paginated results
- Create custom tags with an optional description for comma-separated search keywords
- Add or change category and tags on existing transactions
- Use those saved tags in Ask Preksha through the `@` question picker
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
| **Saaras v4** | Transcribes 25-second browser recordings into editable text |
| **Sarvam 105B** | Identifies the current question's language and script, generates direct replies and narrates computed results |
| **Sarvam Translate (Mayura v1)** | Translates non-English questions into English for the planning pipeline, then translates answers, highlights and follow-up labels back into the question's language; translated figures are checked against the originals |
| **Sarvam Token Factory — GLM-5.3 Flash** | Interprets historical date scope, plans structured questions and proposes Explore scenarios |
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

**Auto** is the default response mode. Ask Preksha detects the language and script of each new question and replies in the same one. You can also ask for another supported language in the question, such as "Reply in Tamil". Sarvam Mayura translates the question into English for planning and calculation, then translates the reply back. If translating the answer fails, or its figures don't match the English original, Preksha shows the English answer. A highlight, chart title or follow-up label that fails to translate can stay in English by itself. If translating the question fails, Preksha processes it in its original language. The sidebar has no language selector. Saved language preferences remain visible on Profile but do not force the response language. The app shell and some chart labels remain partly in English. Saved @ tag names are preserved through translation so they still select the intended transactions.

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
