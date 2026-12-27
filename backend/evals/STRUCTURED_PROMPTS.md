# Structured prompt evaluation

Live sarvam-105b run on 27 December 2026 with the isolated spending fixture and a fixed reference date of 1 April 2026. The fixture contains INR 100 of February spending and INR 21,830 of March spending. The extra February entry deliberately exposes period leakage. The test user was absent after rollback.

## Results

- 12 of 30 turns passed all checks (40%). Seven of 21 conversations passed every turn. 11 of the original 19 turns passed. One of the 11 added turns passed.
- 86 of 100 authorized calls used, including retries. Nine turns retried at least one stage. No extra live runs.
- 12 turns failed plan checks, 11 failed execution checks and 16 failed answer checks. These counts overlap. A failed plan can cause downstream failures.
- 28 turns returned a response, including 13 marked fallback. Two ended in StructuredResponseError.
- 314 offline tests passed. These validate code paths using controlled provider outputs and do not measure real model accuracy.

The existing baseline predates this suite. The score does not establish whether the prompt refactor improved accuracy. The strict grader checks routing, tool order and output structure as well as numerical facts. The raw local run is in `structured-prompts.local.json`. The notes below preserve the original grading.

## Priorities

1. Keep an explicit period separate from grouping. Validate the date evidence before executing a broader query and verify scope inheritance on follow-ups.
2. Distinguish net and gross amounts and reject unrequested payment filters. Check the leading total independently of other amounts in the answer.
3. Investigate narrator fallback frequency and add checks for dimension wording, including payment method versus spending category.
4. Track financial correctness separately from routing and presentation. A table instead of a bar chart and a wrong financial total have different user impact.

## Turn review

| Turn | Case | Result | Failed stages | Observation |
| --- | --- | --- | --- | --- |
| 1 | monthly-spending-series | Pass | - | Monthly buckets and year-to-date scope correct. |
| 2 | auto-english-correction | Pass | - | English clarification despite Hindi fallback. Both extraction and planning retried. |
| 3 | category-explicit-period | Fail | execution, answer | Month used as both grouping and period. Category grouping conflicted twice and no report ran. |
| 4 | category-typo | Fail | answer | Table instead of the expected bar chart. Correct total. |
| 5 | hinglish-total | Fail | plan, execution, answer | Asked for a period in Devanagari instead of answering the Hinglish last-month question. |
| 6 | discovery-ranking | Pass | - | Discovered February and March. Fallback narration. |
| 7 | discovery-ranking | Pass | - | Ranked March correctly. Fallback narration. |
| 8 | year-switch | Fail | plan, execution, answer | Asked for clarification despite an explicit March 2025 request. |
| 9 | year-switch | Fail | plan, execution, answer | April 2026 follow-up returned year-to-date groceries of INR 1,650. |
| 10 | emi | Fail | plan, answer | Concept question classified as a greeting. Reply did explain EMI but used Devanagari. |
| 11 | emi | Fail | plan, execution | Personal EMI question ran a spending report instead of indicating unsupported scope. |
| 12 | groceries-paraphrase | Fail | execution, answer | Used gross purchases of INR 1,700 instead of INR 1,550 after refunds. |
| 13 | category-paraphrase | Pass | - | Category paraphrase returned a reconciled report. |
| 14 | multilingual-views | Pass | - | English pie chart rendered. |
| 15 | multilingual-views | Pass | - | Hindi donut follow-up reused the report. |
| 16 | multilingual-views | Pass | - | Tamil table follow-up reused the report. |
| 17 | chart-routing | Pass | - | Initial category report passed. |
| 18 | chart-routing | Pass | - | Pie request switched the existing view. |
| 19 | chart-routing | Pass | - | Joined piechart spelling switched the existing view. |
| 20 | payment-method | Pass | - | Correct channel groups and INR 21,930 total. Manual review found NEFT called a category in prose. |
| 21 | upi-category | Fail | plan, execution, answer | UPI filter correct but March was treated as another grouping. No report ran. |
| 22 | income-and-savings | Fail | plan, answer | Income amount matched but the query covered year to date instead of March. |
| 23 | income-and-savings | Fail | answer | Inherited that incorrect scope. INR 48,070 instead of INR 48,170. The expected amount also appears as a subgroup. |
| 24 | refund-total | Fail | plan, answer | INR 250 correct. Wrong raw action and monthly grouping instead of one total. |
| 25 | single-day | Fail | plan, execution, answer | INR 400 matched by coincidence. Year to date instead of 8 March. |
| 26 | empty-period | Fail | plan, execution, answer | Asked a question rather than returning no_data for January rent. |
| 27 | hindi-channel-pill | Fail | plan, execution, answer | Invented a UPI filter and dropped last month. INR 1,550 matched by coincidence. |
| 28 | hindi-channel-pill | Fail | answer | Skipped planning correctly but inherited the earlier incorrect date range. |
| 29 | quarterly-series | Fail | plan | Only the raw period label failed. Correct dates, quarter and total. |
| 30 | malayalam-spending | Fail | execution, answer | March scope and INR 21,830 correct. Used a grouped report instead of spending summary. |

Suite SHA-256 `8bf13fdf77a10d6bc9b172c613447f38d046bb45ebe988646c75a65a1083e395`

Engine SHA-256 `66d55fe37afb1445ce17934e40c91fc04eda6ed26a66df8fa8b044be74d877cd`

## Task settings comparison

Same sarvam-105b model, suite, fixture, reference date and grader. Temperature stayed at zero. The baseline used low reasoning and 1,024 tokens throughout. The comparison used medium reasoning and 3,072 tokens for extraction, high and 8,192 for planning, medium and 4,096 for financial narration, and low and 2,048 for conversational replies.

| Metric | Baseline | Task settings |
| --- | ---: | ---: |
| Passed turns | 12/30 | 13/30 |
| Model calls including retries | 86 | 86 |
| Turns failing plan checks | 12 | 14 |
| Turns failing execution checks | 11 | 9 |
| Turns failing answer checks | 16 | 16 |
| Fallback narrations | 13 | 11 |
| Exceptions | 2 | 2 |
| Median seconds per turn | 1.05 | 1.11 |
| Sum of turn times in seconds | 34.97 | 70.93 |

Failure counts overlap. Three turns improved and two regressed. One run per configuration gives limited evidence. Both category-explicit-period and upi-category failed before tool execution with monthly granularity alongside a category dimension. Review how the extraction contract separates the filter period from the grouping before tuning further. Local report in `evals/task-settings.local.json`.
