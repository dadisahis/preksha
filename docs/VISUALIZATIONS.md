# Visualization catalogue

Generated from backend/app/visualizations/registry.py. Regenerate from the project root with
uv run --directory backend python -m scripts.generate_visualizations.

| Component type | Source | Parameters |
| --- | --- | --- |
| kpi_card | metric | None |
| cash_flow | cash_flow | None |
| scenario_comparison | comparison | None |
| commitments_timeline | commitments | None |
| table | breakdown | None |
| bar | breakdown | None |
| line | breakdown | None |
| pie | breakdown | show_percentage, show_legend |
| donut | breakdown | show_percentage, show_legend |

The planner selects display. The server validates it and supplies components[].type.
A KPI uses metric_ref. Other components use dataset_ref. Breakdown rows have label
and value, with units INR_paise or count. Both share parameters default to true.
Pie and donut need a positive total and no negative rows. Otherwise a table explains
the same data. Cash flow, comparison and commitments have renderers awaiting chat tools.

For a display-only change send previous_result_id from the latest result. The planner
uses change_visualization. A process-local cache keeps the last 64 grouped results
across users, keyed by user, account selection and response ID. A restart or eviction
requires a fresh report. New filters or measures require a new query.
