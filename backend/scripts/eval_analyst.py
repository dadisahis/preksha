"""Run explicitly with python -m scripts.eval_analyst. See evals/README.md."""
import argparse
import asyncio
import hashlib
import json
import os
import re
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from time import perf_counter
from pathlib import Path
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models import LedgerEntry, User
from app.schemas.conversation import ConversationRequest
from app.services.conversation import ConversationService
from app.tools.breakdown import SpendingBreakdownTool
from app.tools.dates import ResolveDateRangeTool
from app.tools.registry import ToolRegistry
from app.tools.report import ReportTool
from app.tools.spending import SpendingSummaryTool
from db import database_url, event_loop
from main import app, lifespan
from scripts.seed_data import DATASET, row_values, seed

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "evals/analyst_v1.json"
MISSING = "<missing>"


def lookup(obj, path):
    for index, key in enumerate(path):
        if key == "*" and isinstance(obj, list):
            return [lookup(row, path[index + 1:]) for row in obj]
        if not isinstance(obj, dict) or key not in obj:
            return MISSING
        obj = obj[key]
    return obj



def contains_amount(answer, expected_paise):
    amounts = re.findall(r"(?:INR|\u20b9|Rs\.?)\s*(-?\d[\d,]*(?:\.\d{1,2})?)", answer)
    return any(Decimal(amount.replace(",", "")) * 100 == expected_paise for amount in amounts)


def evaluate(turn, plan, calls, response):
    failures = {"plan": [], "execution": [], "answer": []}

    def check(stage, name, actual, expected):
        if actual != expected:
            failures[stage].append(dict(check=name, expected=expected, actual=actual))

    for key, expected in turn["plan"].items():
        check("plan", key, plan.get(key, MISSING), expected)
    check("execution", "tool order", calls, turn["tools"])
    for path, expected in turn["checks"].items():
        check("answer", path, lookup(response, path.split(".")), expected)
    answer = response.get("answer", "")
    check("answer", "nonempty", bool(answer.strip()), True)
    if "amount" in turn:
        check("answer", "expected amount in prose", contains_amount(answer, turn["amount"]), True)
    if turn.get("reconcile"):
        report = response.get("report") or {}
        rows = report.get("rows", [])
        check("answer", "groups reconcile", bool(rows) and sum(r["value"] for r in rows) == report.get("total"), True)
    if turn.get("terms"):
        check("answer", "concept vocabulary", any(t in answer.lower() for t in turn["terms"]), True)
    if turn.get("no_amount"):
        check("answer", "no invented EMI amount", bool(re.search(r"\d", answer)), False)
    if turn.get("script") == "romanized":
        check("answer", "Latin script", bool(re.search("[a-zA-Z]", answer)) and
              not bool(re.search(r"[\u0900-\u097f]", answer)), True)
    return failures


class TraceGateway:
    def __init__(self, gateway):
        self.gateway = gateway
        self.plans = []
        self.calls = []

    async def complete_json(self, messages, schema):
        self.calls.append(schema["title"])
        result = await self.gateway.complete_json(messages, schema)
        if schema["title"] == "ConversationPlan":
            self.plans.append(result.get("plan") or {})
        return result


class TraceRegistry(ToolRegistry):
    async def execute(self, name, arguments, context):
        self.calls.append(name)
        return await super().execute(name, arguments, context)


async def run(args):
    suite = json.loads(SUITE.read_text())
    cases = [c for c in suite["cases"] if not args.case or c["id"] in args.case]
    if args.case and set(args.case) - {c["id"] for c in cases}:
        raise SystemExit("Unknown case ID")
    if os.getenv("PREKSHA_DB") != "preksha_test":
        raise SystemExit("Set PREKSHA_DB=preksha_test to use the isolated test database.")
    fixture = DATASET.with_name(suite["fixture"])
    data = json.loads(fixture.read_text())
    user = UUID(data["users"][0]["id"])
    engine = create_async_engine(database_url())
    results = []
    try:
        async with lifespan(app), engine.connect() as conn:
            if not app.state.sarvam:
                raise SystemExit("SARVAM_API_KEY is required for live evals.")
            model = app.state.sarvam.chat_model
            tx = await conn.begin()
            try:
                factory = async_sessionmaker(conn, expire_on_commit=False, join_transaction_mode="create_savepoint")
                async with factory() as session, session.begin():
                    if await session.scalar(select(User.id).where(User.id == user)):
                        raise SystemExit("The eval persona already exists in preksha_test. Use a clean migrated test database.")
                    await seed(session, fixture)
                    session.add(LedgerEntry(**row_values({**suite["extra_expense"], "id":str(uuid4()),
                        "account_id":data["accounts"][0]["id"], "kind":"expense"})))
                gateway = TraceGateway(app.state.sarvam)
                registry = TraceRegistry([ReportTool(factory), SpendingBreakdownTool(factory),
                                          ResolveDateRangeTool(), SpendingSummaryTool(factory)])
                service = ConversationService(gateway, registry, factory)
                for case in cases:
                    history, scope = [], None
                    for turn in case["turns"]:
                        gateway.plans.clear()
                        gateway.calls.clear()
                        registry.calls = []
                        started = perf_counter()
                        error = None
                        try:
                            response = await service.answer(user, ConversationRequest(text=turn["text"],
                                reference_date=suite["reference_date"], history=history, previous_scope=scope))
                            payload = response.model_dump(mode="json")
                            history.extend([dict(role="user",content=turn["text"]),dict(role="assistant",content=response.answer)])
                            scope = response.scope or scope
                        except Exception as exc:
                            error = type(exc).__name__
                            payload = {}
                        plan = gateway.plans[-1] if gateway.plans else {}
                        failures = evaluate(turn, plan, registry.calls, payload)
                        results.append(dict(case=case["id"], split=case["split"], text=turn["text"],
                            plan=plan, tools=registry.calls, stages=list(gateway.calls), answer=payload.get("answer"),
                            narration=payload.get("narration_status"), error=error, failures=failures,
                            response=payload, elapsed_seconds=round(perf_counter()-started, 3),
                            plans=list(gateway.plans)))
                        print(case["id"], "FAIL" if any(failures.values()) or error else "PASS", flush=True)
            finally:
                await tx.rollback()
    finally:
        await engine.dispose()
    counts = Counter(stage for row in results for stage, errors in row["failures"].items() if errors)
    passed = sum(not any(r["failures"].values()) and not r["error"] for r in results)
    source_files = [ROOT / "app/prompts.py", ROOT / "app/services/conversation.py",
                    ROOT / "app/services/visualization.py", ROOT / "app/schemas/visualization.py",
                    ROOT / "app/schemas/conversation.py", ROOT / "app/providers/sarvam.py"]
    engine_hash = hashlib.sha256(b"".join(p.read_bytes() for p in source_files)).hexdigest()
    report = dict(engine_sha256=engine_hash, grader_version=2, version=suite["version"], timestamp=datetime.now(timezone.utc).isoformat(), model=model,
        reference_date=suite["reference_date"], suite_sha256=hashlib.sha256(SUITE.read_bytes()).hexdigest(),
        fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(), turns=len(results),
        passed=passed, failed_by_stage=dict(counts), results=results)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"{passed}/{len(results)} turns passed. {args.output}")
    return int(passed != len(results))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--case", action="append", help="Run a single conversation (repeatable)")
    cli.add_argument("--output", type=Path, default=ROOT / "evals/latest.local.json")
    with asyncio.Runner(loop_factory=event_loop) as runner:
        raise SystemExit(runner.run(run(cli.parse_args())))
