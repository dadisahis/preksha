"""Explicit paid Look Back checks on a rolled-back PostgreSQL fixture."""
import argparse
import asyncio
import json
import os
from pathlib import Path
from uuid import UUID

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.schemas.conversation import ConversationRequest
from app.services.conversation import ConversationService
from app.tools.look_back import LookBackTool
from app.tools.dates import ResolveDateRangeTool
from app.tools.registry import ToolRegistry
from db import database_url, event_loop
from main import app, lifespan
from scripts.eval_analyst import TraceGateway
from scripts.seed_data import DATASET, seed

async def run(output, max_calls):
    if os.getenv("PREKSHA_DB") != "preksha_test":
        raise SystemExit("Select preksha_test")
    engine = create_async_engine(database_url())
    rows = []
    fixture = DATASET.with_name("spending_finances.json")
    user = UUID(json.loads(fixture.read_bytes())["users"][0]["id"])
    try:
        async with lifespan(app), engine.connect() as conn:
            tx = await conn.begin()
            try:
                factory = async_sessionmaker(conn, expire_on_commit=False, join_transaction_mode="create_savepoint")
                async with factory() as session:
                    await seed(session, fixture)
                    await session.commit()
                gateway = TraceGateway(app.state.sarvam, max_calls)
                service = ConversationService(gateway, ToolRegistry([
                    LookBackTool(factory), ResolveDateRangeTool(),
                ]), factory)
                previous = None
                questions = [
                    "What if I had spent 30% less on food delivery in March 2026?",
                    "Try 40% instead.",
                    "What if I spent less on food delivery?",
                    "What if I reduced rent by 30%?",
                    "What if I had reduced food delivery by 30% over the last six months?",
                ]
                for i,text in enumerate(questions):
                    try:
                        response = await service.answer(user, ConversationRequest(
                            text=text, reference_date="2026-04-01",
                            previous_result_id=previous if i==1 else None,
                            history=[dict(role="user",content=questions[0]),dict(role="assistant",content="Here is the scenario.")] if i==1 else [],
                        ))
                        if i==0:previous=response.id
                        result=response.look_back
                        expected = i not in (2,3)
                        ok=bool(result)==expected
                        if i in (0,1):ok=ok and result.reduction_paise==[39000,52000][i]
                        if i in (2,3):ok=ok and response.status=="clarification"
                        rows.append(dict(text=text,passed=ok,response=response.model_dump(mode="json")))
                        print(i,ok,response.status, result.reduction_paise if result else None,flush=True)
                    except Exception as exc:
                        rows.append(dict(text=text,passed=False,error=type(exc).__name__))
                        print(i,type(exc).__name__,flush=True)
            finally:
                await tx.rollback()
    finally:
        await engine.dispose()
    output.write_text(json.dumps(dict(calls=gateway.total_calls,planner=app.state.sarvam.task_models,rows=rows),ensure_ascii=False,indent=2),encoding="utf8")
    print(sum(r["passed"] for r in rows),"/",len(rows),gateway.total_calls,flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--max-calls", type=int, default=40)
    parser.add_argument("--output", type=Path,required=True)
    args=parser.parse_args()
    with asyncio.Runner(loop_factory=event_loop) as runner:runner.run(run(args.output, args.max_calls))
