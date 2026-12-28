"""Conversation routing and tools on real PostgreSQL, with mocked model outputs."""
import asyncio
import json
import os
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.schemas.conversation import ConversationRequest
from app.services.conversation import ConversationService
from app.tests.test_conversation import extraction
from app.tools.look_back import LookBackTool
from app.tools.registry import ToolRegistry
from app.tools.dates import ResolveDateRangeTool
from db import database_url, event_loop
from scripts.seed_data import DATASET, seed


@pytest.mark.skipif(os.getenv("PREKSHA_DB") != "preksha_test", reason="Requires PostgreSQL")
def test_conversation_backtest_and_follow_up():
    async def check():
        engine = create_async_engine(database_url())
        fixture = DATASET.with_name("spending_finances.json")
        user = UUID(json.loads(fixture.read_bytes())["users"][0]["id"])
        try:
            async with engine.connect() as conn:
                tx = await conn.begin()
                factory = async_sessionmaker(conn, expire_on_commit=False, join_transaction_mode="create_savepoint")
                try:
                    async with factory() as session:
                        await seed(session, fixture)
                        await session.commit()
                    gateway = SimpleNamespace(complete_json=AsyncMock(side_effect=[
                        extraction(date_mention="March 2026",period="calendar_month",month=3,year=2026,year_reference="explicit"),
                        {"plan":dict(action="look_back",category="food_delivery",percentage=30)},
                        {"template":"Recorded {actual}, hypothetical {hypothetical}, expense reduction {reduction}, additional closing cash {cash_improvement}."},
                        extraction(),
                        {"plan":dict(action="look_back",percentage=40,reuse_scope=True)},
                        TimeoutError(),
                    ]))
                    tool=LookBackTool(factory)
                    tool.execute=AsyncMock(wraps=tool.execute)
                    svc=ConversationService(gateway,ToolRegistry([tool,ResolveDateRangeTool()]),factory)
                    first=await svc.answer(user,ConversationRequest(
                        text="What if I spent 30% less on food delivery in March 2026?",reference_date="2026-04-01"))
                    assert first.look_back.reduction_paise==39000
                    assert first.simulation.type == "look_back"
                    assert first.simulation.result == first.look_back
                    assert svc.simulation_artifact(user, first.id) == first.simulation
                    assert svc.simulation_artifact(UUID(int=22), first.id) is None
                    assert first.narration_status=="generated"
                    assert first.components[-1].type=="scenario_comparison"
                    assert first.execution.context.basis == "observed"
                    assert first.execution.metrics["cash_improvement"].value == 39000
                    assert first.execution.metrics["reduction"].value==39000
                    second=await svc.answer(user,ConversationRequest(
                        text="Try 40%",reference_date="2026-04-01",previous_result_id=first.id))
                    assert second.look_back.reduction_paise==52000
                    assert second.look_back.request.start_date==first.look_back.request.start_date
                    assert second.look_back.request.account_ids==first.look_back.request.account_ids
                    assert second.narration_status=="fallback"
                    assert "520.00" in second.answer
                    calls=gateway.complete_json.await_args_list
                    assert [c.kwargs["task"] for c in calls]==["extraction","planning","narration"]*2
                    assert "previous_look_back" in calls[4].args[0][0]["content"]
                    gateway.complete_json.side_effect=[
                        extraction(), {"plan":dict(action="look_back",category="food_delivery")},
                        {"plan":dict(action="clarify",clarification_question="What percentage should I use?")},
                    ]
                    clarification=await svc.answer(user,ConversationRequest(text="What if I spent less on food delivery?"))
                    assert clarification.status=="clarification"
                    assert tool.execute.await_count==2
                    # A previous result from another user cannot carry scenario state.
                    gateway.complete_json.side_effect=[
                        extraction(), {"plan":dict(action="look_back",percentage=40,reuse_scope=True)},
                        {"plan":dict(action="clarify",clarification_question="Which category and percentage?")},
                    ]
                    await seed_other(factory)
                    other=json.loads(DATASET.read_bytes())["users"][0]["id"]
                    res=await svc.answer(UUID(other),ConversationRequest(text="Try 40%",previous_result_id=first.id))
                    assert res.status=="clarification"
                    assert tool.execute.await_count==2
                finally:
                    await tx.rollback()
        finally:
            await engine.dispose()
    async def seed_other(factory):
        async with factory() as session:
            await seed(session)
            await session.commit()
    with asyncio.Runner(loop_factory=event_loop) as runner:runner.run(check())
