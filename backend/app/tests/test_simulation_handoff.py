"""Restoring a scenario uses its cached result and enforces user scope."""
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import httpx
import pytest

from app.api.financial import repository as repository_dependency
from app.schemas.conversation import ConversationResponse
from app.schemas.look_back import SimulationArtifact
from app.services.conversation import ConversationService
from app.services.look_back import LookBackService
from app.tests.test_look_back import request, repository
from app.tools.registry import ToolRegistry
from main import app


@pytest.mark.asyncio
async def test_handoff_restores_without_recomputation_and_handles_expiration():
    owner, other, scenario = UUID(int=10), UUID(int=11), UUID(int=20)
    result = await LookBackService(repository()).run(owner, request())
    artifact = SimulationArtifact(id=scenario, user_id=owner, reference_date="2026-04-01", result=result)
    service = ConversationService(SimpleNamespace(), ToolRegistry([]), None)
    service._views[(owner, None, scenario)] = ConversationResponse(
        id=scenario, status="answered", answer="", language="en-IN", reference_date="2026-04-01",
        simulation=artifact, look_back=result)
    fake_repository = SimpleNamespace(user=AsyncMock(return_value=object()))
    app.dependency_overrides[repository_dependency] = lambda: fake_repository
    old = getattr(app.state, "conversation", None)
    app.state.conversation = service
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            url = f"/api/users/{owner}/look-back/scenarios/{scenario}"
            restored = await client.get(url)
            assert restored.status_code == 200
            assert restored.json() == artifact.model_dump(mode="json")
            assert (await client.get(f"/api/users/{other}/look-back/scenarios/{scenario}")).status_code == 410
            service._views.clear()
            assert (await client.get(url)).status_code == 410
            fake_repository.user.return_value = None
            assert (await client.get(url)).status_code == 404
    finally:
        app.dependency_overrides.pop(repository_dependency, None)
        app.state.conversation = old



@pytest.mark.asyncio
async def test_manual_revisions_and_stale_conversation_are_rejected(monkeypatch):
    from app.schemas.look_back import LookBackResult
    from app.services.conversation import ScenarioConflict, ScenarioUnavailable
    from app.tests.test_conversation import service, extraction

    owner = UUID(int=10)
    result = await LookBackService(repository()).run(owner, request())
    application, _, gateway = service([])
    artifact = application.store_scenario(owner, result, result.request.end_date)
    assert artifact.revision == 1
    newer = application.store_scenario(owner, result, artifact.reference_date, artifact.id, 1)
    assert newer.revision == 2
    with pytest.raises(ScenarioConflict):
        application.store_scenario(owner, result, artifact.reference_date, artifact.id, 1)
    with pytest.raises(ScenarioUnavailable):
        application.require_scenario(UUID(int=11), artifact.id, 2)

    # A provider reply released after a manual update must not overwrite the update.
    waiting, release = __import__("asyncio").Event(), __import__("asyncio").Event()
    async def provider(messages, schema, **kwargs):
        if schema["title"] == "TurnExtraction":
            return extraction()
        if schema["title"] == "ConversationPlan":
            return {"plan": {"action": "explain_scenario", "scenario_focus": "cash"}}
        waiting.set()
        await release.wait()
        return {"template": "Recorded {actual}, hypothetical {hypothetical}, reduced {reduction}, cash {cash_improvement}."}
    gateway.complete_json.side_effect = provider
    from app.schemas.conversation import ConversationRequest
    job = __import__("asyncio").create_task(application.answer(owner, ConversationRequest(
        text="Why is cash different?", scenario_id=artifact.id, scenario_revision=2,
        reference_date=artifact.reference_date)))
    await waiting.wait()
    application.store_scenario(owner, result, artifact.reference_date, artifact.id, 2)
    release.set()
    with pytest.raises(ScenarioConflict):
        await job
    assert application.simulation_artifact(owner, artifact.id).revision == 3


@pytest.mark.asyncio
async def test_manual_endpoint_updates_shared_snapshot(monkeypatch):
    import app.api.look_back as api
    owner = UUID(int=10)
    result = await LookBackService(repository()).run(owner, request())
    service = ConversationService(SimpleNamespace(), ToolRegistry([]), None)
    old = getattr(app.state, "conversation", None)
    app.state.conversation = service
    fake_repository = SimpleNamespace(user=AsyncMock(return_value=object()))
    app.dependency_overrides[repository_dependency] = lambda: fake_repository
    calculate = AsyncMock(return_value=result)
    monkeypatch.setattr(api.LookBackService, "run", calculate)
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            url = f"/api/users/{owner}/look-back/scenarios"
            created = await client.post(url, json={"request": request().model_dump(mode="json")})
            assert created.status_code == 200, created.text
            snapshot = created.json()
            edited = await client.post(url, json={"request": request().model_dump(mode="json"),
                "scenario_id": snapshot["id"], "expected_revision": 1})
            assert edited.status_code == 200 and edited.json()["revision"] == 2
            outdated = await client.post(url, json={"request": request().model_dump(mode="json"),
                "scenario_id": snapshot["id"], "expected_revision": 1})
            assert outdated.status_code == 409
            assert calculate.await_count == 2
            assert (await client.get(url + "/" + snapshot["id"])).json()["revision"] == 2
            foreign = await client.get(f"/api/users/{UUID(int=11)}/look-back/scenarios/" + snapshot["id"])
            assert foreign.status_code == 410
    finally:
        app.state.conversation = old
        app.dependency_overrides.pop(repository_dependency, None)


@pytest.mark.asyncio
async def test_explanation_uses_current_manual_revision_without_replaying():
    from app.tests.test_conversation import service, extraction
    from app.schemas.conversation import ConversationRequest
    owner = UUID(int=10)
    original = await LookBackService(repository()).run(owner, request())
    updated = await LookBackService(repository()).run(owner, request(percentage=25))
    application, _, gateway = service([
        extraction(), {"plan": {"action": "explain_scenario", "scenario_focus": "cash"}},
        {"template": "Recorded {actual}, hypothetical {hypothetical}, reduced {reduction}, cash {cash_improvement}."},
    ])
    artifact = application.store_scenario(owner, original, original.request.end_date)
    artifact = application.store_scenario(owner, updated, artifact.reference_date, artifact.id, 1)
    response = await application.answer(owner, ConversationRequest(text="Explain the latest result",
        reference_date=artifact.reference_date, scenario_id=artifact.id, scenario_revision=2))
    assert response.simulation.revision == 2
    assert response.look_back.request.percentage == 25
    assert response.look_back.reduction_paise == 100
    assert not application.registry.tools.get("look_back")
