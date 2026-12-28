# Analyst evaluations

See the [isolated planner comparison](PLANNER_COMPARISON.md) for Token Factory results, costs and reproduction steps.

Run from the repository root using PowerShell.

~~~powershell
$env:PREKSHA_DB='preksha_test'
uv run --directory backend python -m scripts.eval_analyst
~~~

The runner defaults to a 100-call budget across all turns and retries. Use `--max-calls` to lower the cap. This invokes live sarvam-105b calls using the configured SARVAM_API_KEY. Run individual conversations while investigating failures.

~~~powershell
uv run --directory backend python -m scripts.eval_analyst --case category-typo
uv run --directory backend python -m scripts.eval_analyst --case discovery-ranking --output evals/ranking.local.json
~~~

The test database must be migrated and free of the eval persona. The runner seeds spending_finances.json and a February expense of INR 100 inside an outer transaction. Every run rolls back its fixture and extra transaction, including on errors. Run this suite serially against the test database.

## Coverage and grading

analyst_v1.json defines twenty-two conversations and thirty-one turns with reference date April 1, 2026. The fixture contains purchase months February and March. Year-to-date spending is INR 21,930 and March net spending is INR 21,830.

The two-groupings case expects a clarification without a query. Time-series cases grade the planner dimension independently of the extracted period. The monthly-spending-series case checks chronological grouping over the default year-to-date range. The auto-english-correction case checks an English correction with a Hindi fallback and no financial query. The runner combines TurnExtraction and ConversationPlan for grading. Cases cover category reports with a typo, Hinglish total spending, month discovery and ranking, a date follow-up after a different explicit year, concept versus personal EMI requests, and two paraphrase cases.

The additional cases exercise payment-method grouping, UPI filtering, income and savings, refunds, a single date, no matching entries, a Hindi payment-method pill, quarterly buckets and Malayalam spending. The Hindi pill must preserve March groceries and use only the narrator. The report records the total number of attempted model calls.

Each turn scores three stages independently.

- Plan checks compare requested action, measure, dimension, filters, date semantics or intent fields.
- Execution checks compare tool names and order.
- Answer checks compare structured financial results, visible amounts, language/script, presentation metadata and reconciliation. The chart-routing case checks both spaced and joined pie chart requests. Display-only turns should call render_visualization alone. The multilingual-views case checks an English pie chart, a Hindi donut follow-up and a Tamil table follow-up without repeating the report query. Both original category cases require a single bar chart without a duplicate total card. The saved baseline predates these checks and the change from a default table to a bar chart.

Plan checks intentionally require the specified semantic labels. A numerically correct custom date range can still fail a calendar-label check. This identifies model-owned date arithmetic that bypasses the intended symbolic date contract.

The amount grader accepts INR, rupee-sign and Rs amounts, including Indian comma formatting and sentence-ending punctuation. Concept keyword and script checks are basic automated signals. Tone, multilingual fluency, unsupported claims and nuanced financial explanations also need human review.

## Reports

[Structured prompt run and turn-by-turn findings](STRUCTURED_PROMPTS.md)

The default output is latest.local.json, ignored by Git. baseline_v1.json is historical. Only compare reports with identical case sets and compatible grader versions. Reports include model, reference date, suite/fixture/source hashes, response data, raw planner attempts, model-call stage names, tool names, elapsed time and failures per turn.

Exit code 0 means every selected turn passed. Exit code 1 indicates evaluation failures. A failed baseline is a measurement of current quality.

Ordinary pytest runs the offline grader tests without model calls.

~~~powershell
$env:PREKSHA_DB='preksha_test'
uv run --directory backend python -m pytest -q
~~~

Freeze the suite while comparing engine changes. Preserve the baseline and write candidate runs to a different output path. Compare per-turn failures, stage failures, repair attempts and fallback status as well as the overall score. Provider output varies, so repeat a focused case before treating a single result as a reliable improvement.

The two cases marked holdout provide paraphrase coverage. Their wording is visible in this repository and this small set cannot establish broad generalization. Expand with unseen questions and more supported languages as the engine evolves.
