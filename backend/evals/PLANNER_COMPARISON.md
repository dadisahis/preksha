# Planner comparison ? 28 December 2026

GLM-5.3 Flash is the selected planner. It tied for accuracy with the same reasoning setting as the baseline, with the lowest estimated cost of the three alternatives. Qwen was the fastest alternative by median latency.

## Full production planner prompt

| Model | First-pass matches | Median | p95 | Input / output tokens | Estimated INR |
| --- | ---: | ---: | ---: | ---: | ---: |
| sarvam-105b | 15/30 | 0.40s | 12.81s | 84,994 / 35,834 | 1.16 |
| glm5.3-flash | 29/30 | 0.92s | 1.28s | 79,652 / 4,625 | 1.00 |
| deepseekv4.1-flash-1214 | 29/30 | 1.11s | 2.30s | 121,076 / 7,592 | 1.13 |
| qwen38-27b | 29/30 | 0.65s | 1.68s | 82,031 / 4,554 | 2.14 |

The current prompt worked substantially better on the other three models. A single trial per question cannot rank the tied models confidently. Latencies include network time and concurrent calls across models. Cost estimates use [Sarvam catalogue rates](https://api.sarvam.ai/v2/models) including cached input, before GST. Across both experiments 150 calls cost an estimated INR 6.28.

All four ran through the SDK V2 endpoint at temperature zero and 8,192 max tokens. Reasoning was high except for [Qwen structured output](https://docs.sarvam.ai/api/token-factory/models/qwen-3-8-27b), which requires none. Four baseline structured failures exhausted 8,192 tokens. Six baseline failures selected financial_report instead of spending_summary. A routing mismatch alone does not establish an incorrect rupee amount.

For "Split spending by payment method" the baseline invented a UPI filter. The alternatives grouped without it. For "Meri EMI kitni hai?" the benchmark expects unsupported. GLM and Qwen requested clarification, a potentially reasonable response. DeepSeek attempted a spending summary with an extra category. All three failed the strict target.

## Prompt sensitivity

Every other planner case in suite order starting with the first, same context, one additional call per case per model. Sarvam went from 8/15 to 7/15 and GLM from 15/15 to 14/15. This shorter prompt provided no observed gain. Other prompt designs remain untested.

## Method and limitations

The benchmark skips the preset channel pill. It supplies hand-checked date phrases, language, script and fixed synthetic follow-up context. The planner sees the production catalogue and schema. No prior model answer changes a later case. Scoring checks expected action, selected intent fields, measure, grouping, filters, requested display, required scope reuse and action validation where applicable. It does not grade all parameter choices, run SQL, exercise production repairs or measure end-to-end financial correctness. The earlier 16/31 end-to-end score measures a different task.

## Case results

Each cell shows failed checks or a pass. The last two columns use the shorter prompt.

| Case | Sarvam | GLM | DeepSeek | Qwen | Short Sarvam | Short GLM |
| --- | --- | --- | --- | --- | --- | --- |
| monthly-spending-series | Pass | Pass | Pass | Pass | Pass | action |
| two-groupings | action | Pass | Pass | Pass | - | - |
| auto-english-correction | Pass | Pass | Pass | Pass | action | Pass |
| category-explicit-period | Pass | Pass | Pass | Pass | - | - |
| category-typo | Pass | Pass | Pass | Pass | category, filter_evidence | Pass |
| hinglish-total | Pass | Pass | Pass | Pass | - | - |
| discovery-ranking | operation, measure, validation | Pass | Pass | Pass | action | Pass |
| discovery-ranking.2 | StructuredResponseError | Pass | Pass | Pass | - | - |
| year-switch | action | Pass | Pass | Pass | action | Pass |
| year-switch.2 | Pass | Pass | Pass | Pass | - | - |
| emi | kind | Pass | Pass | Pass | Pass | Pass |
| emi.2 | kind | action, kind | action, kind | action | - | - |
| groceries-paraphrase | action | Pass | Pass | Pass | action | Pass |
| category-paraphrase | Pass | Pass | Pass | Pass | - | - |
| multilingual-views | Pass | Pass | Pass | Pass | Pass | Pass |
| multilingual-views.2 | Pass | Pass | Pass | Pass | - | - |
| multilingual-views.3 | Pass | Pass | Pass | Pass | Pass | Pass |
| chart-routing | Pass | Pass | Pass | Pass | - | - |
| chart-routing.2 | StructuredResponseError | Pass | Pass | Pass | StructuredResponseError | Pass |
| chart-routing.3 | StructuredResponseError | Pass | Pass | Pass | - | - |
| payment-method | payment_channel | Pass | Pass | Pass | payment_channel, filter_evidence | Pass |
| upi-category | Pass | Pass | Pass | Pass | - | - |
| income-and-savings | Pass | Pass | Pass | Pass | Pass | Pass |
| income-and-savings.2 | StructuredResponseError | Pass | Pass | Pass | - | - |
| refund-total | Pass | Pass | Pass | Pass | Pass | Pass |
| single-day | action | Pass | Pass | Pass | - | - |
| empty-period | action | Pass | Pass | Pass | action | Pass |
| hindi-channel-pill | action | Pass | Pass | Pass | - | - |
| quarterly-series | Pass | Pass | Pass | Pass | Pass | Pass |
| malayalam-spending | action | Pass | Pass | Pass | - | - |

## Reproducing with paid calls

Obtain approval before a live run. From backend, use new trace filenames. No database is needed.

~~~powershell
uv run python -m scripts.eval_planner --max-calls 120 --output evals/full-repeat.local.json
uv run python -m scripts.eval_planner --short --models sarvam-105b glm5.3-flash --max-calls 30 --output evals/short-repeat.local.json
~~~

To opt into V2 for planning only, set SARVAM_PLANNER_MODEL=glm5.3-flash in the root .env and restart FastAPI. The application now defaults to GLM Flash. Set SARVAM_PLANNER_MODEL to an empty string to restore the original route. The compact prompt is benchmark-only. Production extraction and narration remain on sarvam-105b.

## End-to-end check after enabling GLM Flash

The same analyst suite, fixture, reference date, inference budgets and grader were used for both runs. These scores include the full conversation path and one preset turn. They are distinct from the isolated planner benchmark.

| Check | Sarvam 105B planner | GLM Flash planner |
| --- | ---: | ---: |
| Passed | 16/31 | 29/31 |
| Turns failing plan checks | 11 | 0 |
| Turns failing execution checks | 9 | 0 |
| Turns failing answer checks | 14 | 2 |
| Fallback wording | 13 | 13 |
| Median turn time | 1.12 s | 1.48 s |
| Model calls | 90 | 88 |

The payment-method report recovered the full INR 21,930. The Hinglish total used Devanagari and the EMI explanation failed reply validation. Results describe single runs on this fixture. No broad accuracy guarantee follows from a pass.
