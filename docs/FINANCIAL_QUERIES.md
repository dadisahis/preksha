# Historical financial queries

Ask Preksha uses one read-only SQLAlchemy compiler in [financial_query.py](../backend/app/services/financial_query.py). The public conversation endpoint and the three existing financial tool interfaces stay compatible. There is no new table or migration.

## How a question becomes a query

For “Show monthly spending”, the language and date extractor returns no requested period. The planner selects net spending and sets the dimension to month. Only the planner selects grouping. In a category report for last month, the period is last_month and the dimension is category. The application chooses the current calendar year through the reference date for a fresh request. A follow-up can reuse the earlier window. The calendar tool supplies inclusive dates.

For a reference date of 27 December 2026 the validated report request looks like this.

~~~json
{
  "measure": "net_spending",
  "dimension": "month",
  "ordering": "group_asc",
  "start_date": "2026-01-01",
  "end_date": "2026-12-27"
}
~~~

New grouped report filters must match literal values or phrases quoted from the question. A follow-up can reuse filters from previous scope. If filter evidence is missing after one repair, the service asks for clarification. A quote confirms that the words were present, but matching their meaning still depends on the planner.

The authenticated scope must come from the application. In this prototype the route selects a user and the backend verifies that any selected accounts belong to that user. Production authentication is still pending. The query joins observed ledger entries to accounts, restricts the owner and INR currency, filters by expense kind and date, and sums signed amounts per month. Refunds reduce net spending. Each month includes its year. The result feeds the chart, verification checklist and narration.

Only buckets with records are returned. Missing months do not establish zero spending. An incomplete current period is included through the reference date. No change percentages, forecasts or anomaly scores are computed.

## Maintaining metadata

- `COLUMNS` maps approved ORM fields to meanings and roles. The catalogue reads actual SQLAlchemy column names and types. It contains no row samples. Internal references, free-text descriptions and contact data are excluded.
- `METRICS` binds a measure key to its meaning, eligible ledger kinds, unit and SQL expression. Monetary values use integer paise. Expense measures are net spending, gross purchases, refunds and purchase count. Transaction count covers income and expense entries including reversals. Income is signed recorded income. Savings is income less net spending, excluding transfers and adjustments.
- `GROUPS` supplies the grouping expression and description. Supported choices are total, day, ISO week, month, calendar quarter, year, category, payment channel, account name, account kind, institution and counterparty. Accounts with identical display names group together.
- `ReportSpec` accepts one measure and one grouping, plus optional expense category, account kind and payment channel. Savings is restricted to totals and time buckets without payment channel filters. A missing category includes untagged entries. Add new dimensions and metrics to the registries and test their scope, units, fallback text and UI. The model cannot submit SQL or arbitrary column names.

## Execution

`financial_report` returns grouped values. `spending_breakdown` preserves purchase-month discovery and highest-month ties. `spending_summary` retains its gross, refund and evidence contract with totals calculated before the 20-row preview limit. Each uses `FinancialQueryService.execute`. The service validates the statement and bound values against the approved query before execution.

Balance snapshots, upcoming obligations, and the Home cash-account overview have separate semantics. Joining every balance snapshot to ledger rows would multiply transactions. Keep those queries separate until a specific as-of contract is designed.

Run the offline regression tests from the repository root using PowerShell.

~~~powershell
$env:PREKSHA_DB='preksha_test'
uv run --directory backend --no-sync python -m pytest -q
~~~

The optional live eval `monthly-spending-series` requires approval for paid provider calls.
