import asyncio
from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest

from app.services.explore import ExploreRecommendations, localized_look_back_title, localized_look_ahead_title
from app.services.scenario_presentation import ScenarioPresentationService
from app.services.look_back import LookBackService
from app.tests.test_look_back import repository, request
from app.tests.test_conversation import service
from app.services.conversation import ScenarioConflict


def evidence(category="food_delivery"):
    return date(2026,1,1), date(2026,6,30), (UUID(int=1),), UUID(int=1), {
        category: dict(net_paise=10000, purchase_count=10, refunds_paise=0, protected_paise=0)
    }


@pytest.mark.asyncio
async def test_suggestions_are_scoped_cached_and_use_aggregates():
    gateway = SimpleNamespace(complete_json=AsyncMock(return_value={"candidates":[
        dict(category="food_delivery",percentage=20,rationale="Explore a reduction in recurring delivery costs.")
    ]}))
    model = ExploreRecommendations(None, gateway)
    model.evidence = AsyncMock(return_value=evidence())
    result = await model.recommend(UUID(int=10),date(2026,7,1))
    assert result.source == "model"
    assert result.items[0].request.percentage == 20
    assert result.items[0].observed_net_paise == 10000
    assert result.items[0].request.account_ids == (UUID(int=1),)
    await model.recommend(UUID(int=10),date(2026,7,1))
    assert gateway.complete_json.await_count == 1
    await model.recommend(UUID(int=11),date(2026,7,1))
    assert gateway.complete_json.await_count == 2
    prompt = gateway.complete_json.await_args.args[0][0]["content"]
    assert str(UUID(int=1)) not in prompt
    assert "purchase_count" in prompt


@pytest.mark.asyncio
@pytest.mark.parametrize("bad", [
    {"candidates":[dict(category="rent",percentage=30,rationale="Cut rent")]},
    {"candidates":[dict(category="food_delivery",percentage=20,rationale="Saves 5000")]},
    {"candidates":[]},
])
async def test_bad_proposals_fall_back_to_supported_data(bad):
    gateway=SimpleNamespace(complete_json=AsyncMock(return_value=bad))
    model=ExploreRecommendations(None,gateway)
    model.evidence=AsyncMock(return_value=evidence())
    result=await model.recommend(UUID(int=10),date(2026,7,1))
    assert result.source=="fallback"
    assert result.items[0].request.category=="food_delivery"
    assert result.items[0].observed_net_paise==10000


@pytest.mark.asyncio
async def test_empty_history_avoids_model_and_concurrent_loads_share_call():
    gateway=SimpleNamespace(complete_json=AsyncMock(return_value={"candidates":[
        dict(category="food_delivery",percentage=20,rationale="Compare a smaller delivery spend.")
    ]}))
    model=ExploreRecommendations(None,gateway)
    model.evidence=AsyncMock(return_value=(*evidence()[:4],{}))
    assert not (await model.recommend(UUID(int=10),date(2026,7,1))).items
    gateway.complete_json.assert_not_awaited()
    model.evidence.return_value=evidence()
    await asyncio.gather(*(model.recommend(UUID(int=10),date(2026,7,1)) for _ in range(3)))
    assert gateway.complete_json.await_count==1


@pytest.mark.asyncio
async def test_look_ahead_model_candidates_are_scoped_and_cached():
    gateway=SimpleNamespace(complete_json=AsyncMock(return_value={"candidates":[
        dict(kind="income_delay",horizon_days=30,reduction_percentage=None,
             rationale="Compare a later receipt with the listed obligations.")
    ]}))
    model=ExploreRecommendations(None,gateway)
    selected=SimpleNamespace(id=UUID(int=2))
    evidence={
        "account_count":1,"opening_balance_known":True,"incoming_count":1,"outflow_count":2,
        "postponable_count":1,"subscription_count":0,"reducible_plan_count":0,
        "reducible_history_count":0,"available_kinds":{
            "income_delay":True,"purchase_postponement":True,"subscription_pause":False,
            "spending_reduction":False,"cash_buffer":True,
        },
    }
    model.look_ahead_evidence=AsyncMock(return_value=(selected,evidence))
    result=await model.look_ahead_recommend(UUID(int=10),date(2026,7,1))
    assert result.source=="model"
    assert result.items[0].kind=="income_delay"
    assert result.items[0].account_id==UUID(int=2)
    await model.look_ahead_recommend(UUID(int=10),date(2026,7,1))
    assert gateway.complete_json.await_count==1


@pytest.mark.asyncio
@pytest.mark.parametrize("bad", [
    {"candidates":[dict(kind="subscription_pause",horizon_days=30,reduction_percentage=20,
                        rationale="Pause the recurring charge")]},
    {"candidates":[dict(kind="income_delay",horizon_days=30,reduction_percentage=10,
                        rationale="Delay 5000 rupees")]},
    {"candidates":[]},
])
async def test_bad_look_ahead_proposals_fall_back(bad):
    evidence={
        "account_count":1,"opening_balance_known":True,"incoming_count":1,"outflow_count":1,
        "postponable_count":1,"subscription_count":0,"reducible_plan_count":0,
        "reducible_history_count":0,"available_kinds":{
            "income_delay":True,"purchase_postponement":True,"subscription_pause":False,
            "spending_reduction":False,"cash_buffer":True,
        },
    }
    gateway=SimpleNamespace(complete_json=AsyncMock(return_value=bad))
    model=ExploreRecommendations(None,gateway)
    model.look_ahead_evidence=AsyncMock(return_value=(SimpleNamespace(id=UUID(int=2)),evidence))
    result=await model.look_ahead_recommend(UUID(int=10),date(2026,7,1))
    assert result.source=="fallback"
    assert [item.kind for item in result.items[:2]]==["income_delay","purchase_postponement"]


@pytest.mark.asyncio
async def test_look_ahead_empty_account_history_has_no_data():
    gateway=SimpleNamespace(complete_json=AsyncMock())
    model=ExploreRecommendations(None,gateway)
    model.look_ahead_evidence=AsyncMock(return_value=(None,{}))
    result=await model.look_ahead_recommend(UUID(int=10),date(2026,7,1))
    assert result.source=="no_data"
    assert result.items==[]
    gateway.complete_json.assert_not_awaited()


def test_recommendation_titles_follow_language_and_script():
    assert "कम" in localized_look_back_title("dining_out",20,"hi-IN","native")
    assert "less" not in localized_look_back_title("dining_out",20,"hi-IN","romanized").lower()
    assert "কম" in localized_look_back_title("dining_out",20,"bn-IN","native")
    assert "என்ன" in localized_look_ahead_title("income_delay","ta-IN","native")
    assert "Agar" in localized_look_ahead_title("income_delay","hi-IN","romanized")


@pytest.mark.asyncio
async def test_presentation_reuses_registry_and_drops_invented_metrics():
    result=await LookBackService(repository()).run(UUID(int=10),request())
    gateway=SimpleNamespace(complete_json=AsyncMock(return_value={"components":[
        {"type":"kpi_card","metric_ref":"minimum_balance"},
        {"type":"bar","dataset_ref":"monthly_reduction"},
        {"type":"kpi_card","metric_ref":"invented_profit"},
        {"type":"kpi_card","metric_ref":"actual"},
    ]}))
    selector=ScenarioPresentationService(gateway)
    presentation=await selector.select(result,date(2026,4,1))
    assert presentation.source=="model"
    assert "invented_profit" not in [c.metric_ref for c in presentation.components]
    item=next(c for c in presentation.components if c.metric_ref=="minimum_balance")
    assert item.label is None
    assert presentation.execution.metrics["reduction"].value==120
    assert sum(r.value for r in presentation.execution.datasets["monthly_reduction"].rows)==120
    await selector.select(result,date(2026,4,1))
    assert gateway.complete_json.await_count==1


@pytest.mark.asyncio
async def test_late_presentation_cannot_replace_new_result():
    result=await LookBackService(repository()).run(UUID(int=10),request())
    application,_,_=service([])
    first=application.store_scenario(UUID(int=10),result,date(2026,4,1))
    waiting,release=asyncio.Event(),asyncio.Event()
    async def select(*args):
        waiting.set()
        await release.wait()
        return first.presentation
    application.presentation_service=SimpleNamespace(select=select)
    task=asyncio.create_task(application.select_scenario_presentation(UUID(int=10),first.id,1))
    await waiting.wait()
    application.store_scenario(UUID(int=10),result,date(2026,4,1),first.id,1)
    release.set()
    with pytest.raises(ScenarioConflict):
        await task
    assert application.simulation_artifact(UUID(int=10),first.id).revision==2



@pytest.mark.asyncio
async def test_speech_keeps_user_scope_and_validates_inputs():
    import base64
    import httpx
    from app.api.financial import repository as repository_dependency
    from main import app
    gateway=SimpleNamespace(synthesize=AsyncMock(return_value=(b"test audio",)))
    repo=SimpleNamespace(user=AsyncMock(return_value=object()),session=SimpleNamespace(rollback=AsyncMock()))
    old=getattr(app.state,"sarvam",None)
    app.state.sarvam=gateway
    app.dependency_overrides[repository_dependency]=lambda:repo
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://test") as client:
            url=f"/api/users/{UUID(int=10)}/explore/speech"
            spoken=await client.post(url,json={"text":"Your scenario is ready.","language":"en-IN"})
            assert spoken.status_code==200
            assert base64.b64decode(spoken.json()["chunks"][0])==b"test audio"
            assert (await client.post(url,json={"text":"x"*1001,"language":"en-IN"})).status_code==422
            repo.user.return_value=None
            assert (await client.post(url,json={"text":"No access.","language":"en-IN"})).status_code==404
            assert gateway.synthesize.await_count==1
    finally:
        app.state.sarvam=old
        app.dependency_overrides.pop(repository_dependency,None)
