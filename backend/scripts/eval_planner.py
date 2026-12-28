"""Explicit live benchmark. Never calls extraction, narration or a database."""
import argparse
import asyncio
import json
import os
from pathlib import Path
from time import perf_counter

import httpx
from dotenv import dotenv_values
from sarvamai import AsyncSarvamAI

from app.providers.sarvam import SarvamGateway
from app.schemas.conversation import ConversationPlan, ConversationRequest, TurnExtraction
from app.services.conversation import planner_messages, unsupported_filters, validate_narration_language
from app.services.financial_query import ReportSpec
from app.tools.breakdown import SpendingBreakdownTool
from app.tools.dates import ResolveDateRangeTool
from app.tools.registry import ToolRegistry
from app.tools.report import ReportTool
from app.tools.spending import SpendingSummaryTool
from app.tools.visualization import RenderVisualizationTool

ROOT = Path(__file__).resolve().parents[1]
MODELS = ("sarvam-105b", "glm5.3-flash", "deepseekv4.1-flash-1214", "qwen38-27b")
FILTERS = ("category", "payment_channel", "account_kind")
# Only the exact date phrase, clarification flag and locale enter the production planner.
DATES = {
    "auto-english-correction": "a month", "category-explicit-period": "last month",
    "hinglish-total": "pichle mahine", "year-switch": "March 2025",
    "year-switch.2": "April this year", "groceries-paraphrase": "the month before this one",
    "upi-category": "March 2026", "income-and-savings": "last month",
    "refund-total": "March 2026", "single-day": "8 March 2026",
    "empty-period": "January 2026", "quarterly-series": "2026",
}
LANG = {"hinglish-total": "hinglish", "emi": "hinglish", "emi.2": "hinglish",
        "multilingual-views.2": "hi-IN", "multilingual-views.3": "ta-IN",
        "hindi-channel-pill": "hi-IN", "malayalam-spending": "ml-IN"}
PRIOR_REPLIES = {
    "discovery-ranking": ["Purchases were recorded in February and March."],
    "year-switch": ["No groceries were recorded for March 2025."],
    "emi": ["EMI ka matlab hai har mahine ki ek tay kist."],
    "income-and-savings": ["Here is your recorded income for March 2026."],
    "chart-routing": ["Here is your spending by category.", "Here is the pie chart."],
    "multilingual-views": ["Here is the category pie chart.", "Here is the donut chart."],
}


def cases():
    suite = json.loads((ROOT / "evals/analyst_v1.json").read_text(encoding="utf8"))
    registry = ToolRegistry([RenderVisualizationTool(), ReportTool(None), SpendingBreakdownTool(None),
                             ResolveDateRangeTool(), SpendingSummaryTool(None)])
    for case in suite["cases"]:
        base = case["id"]
        history = []
        for i, turn in enumerate(case["turns"]):
            if turn.get("follow_up_key"):
                continue
            key = base if not i else f"{base}.{i+1}"
            text = turn["text"]
            lang = LANG.get(key, "en-IN")
            locale = dict(language="hi-IN" if lang == "hinglish" else lang,
                          script_style="romanized" if lang == "hinglish" else "native")
            phrase = DATES.get(key)
            if key in ("hindi-channel-pill", "malayalam-spending"):
                phrase = " ".join(text.split()[:2])
            assert not phrase or phrase in text
            extracted = TurnExtraction(**locale, explicit_language=False, date_mention=phrase,
                                       requires_date_clarification=key == "auto-english-correction")
            previous = view = None
            if i and base != "emi":
                previous = dict(operation="monthly_totals", start_date="2026-01-01", end_date="2026-04-01")
                if base == "year-switch":
                    previous.update(start_date="2025-03-01", end_date="2025-03-31", category="groceries")
                elif base == "income-and-savings":
                    previous.update(start_date="2026-03-01", end_date="2026-03-31")
                    view = ReportSpec(measure="income", dimension="total").model_dump(mode="json")
                elif base == "discovery-ranking":
                    previous.update(operation="list_months")
                    view = {"dimension": "month"}
                else:
                    view = ReportSpec(dimension="category").model_dump(mode="json")
            req = ConversationRequest(text=text, reference_date=suite["reference_date"],
                                      previous_scope=previous, history=history, **locale)
            expected = {k:v for k,v in turn["plan"].items() if k in
                        {"action","dimension","measure","operation","kind","display","reuse_scope",*FILTERS}}
            expected.setdefault("action", "financial_report")
            if expected["action"] in ("financial_report", "spending_summary", "spending_breakdown"):
                expected.setdefault("measure", "net_spending")
                for field in FILTERS:
                    expected.setdefault(field, None)
                if expected["action"] == "financial_report":
                    expected.setdefault("dimension", "total")
            if key == "discovery-ranking.2":
                expected["reuse_scope"] = True
            yield key, req, planner_messages(req, extracted, locale, registry, view), expected
            if i+1 < len(case["turns"]) and base in PRIOR_REPLIES:
                history.extend([dict(role="user", content=text),
                                dict(role="assistant", content=PRIOR_REPLIES[base][i])])


def grade(output, request, expected):
    plan = ConversationPlan.model_validate(output).plan
    values = plan.model_dump(mode="json")
    if plan.measure is None:
        values["measure"] = "net_spending"
    if plan.action == "financial_report" and not plan.dimension:
        values["dimension"] = "total"
    errors = [k for k,v in expected.items() if values.get(k) != v]
    invented = [k for k in FILTERS if values[k] and values[k] != expected.get(k)]
    try:
        if plan.action == "financial_report" and not plan.dimension:
            plan.dimension = "total"
        action = plan.to_action()
        if plan.action == "clarify":
            validate_narration_language(action.clarification_question, request.language, request.script_style)
        if plan.action == "financial_report" and unsupported_filters(plan, request.text, request.previous_scope, None):
            errors.append("filter_evidence")
    except ValueError:
        errors.append("validation")
    return dict(errors=errors, invented=invented, predicted={k:values[k] for k in expected})


async def run(args):
    key = os.getenv("SARVAM_API_KEY") or dotenv_values(ROOT.parent / ".env").get("SARVAM_API_KEY")
    if not key:
        raise SystemExit("Missing Sarvam API key")
    jobs = list(cases())
    if args.short:
        from app.prompts import compact_planning_prompt
        jobs = jobs[::2]
    if len(jobs)*len(args.models) > args.max_calls:
        raise SystemExit("Insufficient call budget")
    rows = []
    if not args.output.name.endswith(".local.json"):
        raise SystemExit("Use a fresh *.local.json trace file")
    args.output.open("x").close()
    usage = {}

    async def measure(response):
        await response.aread()
        if response.is_success:
            usage[asyncio.current_task()] = response.json().get("usage")

    async with httpx.AsyncClient(timeout=55, event_hooks={"response": [measure]}) as client:
        sdk = AsyncSarvamAI(api_subscription_key=key, httpx_client=client)
        async def bench(model):
            gateway = SarvamGateway(sdk, task_models={"planning": model})
            for name, request, messages, expected in jobs:
                if args.short:
                    context = json.loads(messages[0]["content"].split("## Application context\n")[1])
                    messages = [dict(role="system", content=compact_planning_prompt(context)), *messages[1:]]
                row = dict(model=model, case=name, variant="compact" if args.short else "full",
                           reasoning_effort=gateway.effort_for("planning"))
                rows.append(row)
                start = perf_counter()
                try:
                    task = asyncio.create_task(gateway.complete_json(
                        messages, ConversationPlan.model_json_schema(), task="planning"))
                    output = await asyncio.wait_for(task, 65)
                    row.update(grade(output, request, expected))
                except Exception as exc:
                    row.update(errors=[type(exc).__name__], status=getattr(exc, "status_code", None))
                row["usage"] = usage.pop(task, None)
                row["seconds"] = round(perf_counter()-start, 3)
                args.output.write_text(json.dumps(rows, indent=2))
                print(model, name, row["errors"], flush=True)
                if row.get("status") in (400,401,403,404,429):
                    break
        await asyncio.gather(*(bench(model) for model in args.models))
    for model in args.models:
        trials = [r for r in rows if r["model"] == model]
        print(model, sum(not r["errors"] for r in trials), "/", len(jobs), "attempted", len(trials))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", choices=MODELS, nargs="+", default=MODELS)
    parser.add_argument("--short", action="store_true")
    parser.add_argument("--max-calls", type=int, default=120)
    parser.add_argument("--output", type=Path, required=True)
    asyncio.run(run(parser.parse_args()))
