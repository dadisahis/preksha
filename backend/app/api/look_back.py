"""Run a historical comparison without saving or changing financial records."""
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request

from app.api.financial import Repo, ScopedUser
from app.schemas.explore import (
    LookAheadRecommendations, RecommendationContext, Recommendations, RevisionRequest, SpeechRequest,
)
from app.schemas.look_back import LookBackRequest, LookBackResult, SimulationArtifact, ScenarioRun
from app.services.look_back import LookBackService
from app.services.conversation import ScenarioConflict, ScenarioUnavailable

router = APIRouter(prefix="/users", tags=["Look Back"])


@router.post("/{user_id}/look-back", response_model=LookBackResult)
async def look_back(user_id: UUID, body: LookBackRequest, repo: Repo, user: ScopedUser):
    try:
        return await LookBackService(repo).run(user_id, body)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error



@router.get("/{user_id}/look-back/scenarios/{scenario_id}", response_model=SimulationArtifact)
async def get_scenario(user_id: UUID, scenario_id: UUID, user: ScopedUser, request: Request):
    service = getattr(request.app.state, "conversation", None)
    artifact = service.simulation_artifact(user_id, scenario_id) if service else None
    if artifact is None:
        raise HTTPException(410, "This scenario is no longer available. Return to the conversation to run it again.")
    return artifact



@router.post("/{user_id}/look-back/scenarios", response_model=SimulationArtifact)
async def run_scenario(user_id: UUID, body: ScenarioRun, repo: Repo, user: ScopedUser, request: Request):
    service = request.app.state.conversation
    try:
        previous = service.require_scenario(user_id, body.scenario_id, body.expected_revision) if body.scenario_id else None
        from app.dates import current_date_in_india
        reference = previous.reference_date if previous else current_date_in_india()
        result = await LookBackService(repo).run(user_id, body.request, as_of=reference)
        return service.store_scenario(user_id, result, reference, body.scenario_id, body.expected_revision)
    except ScenarioConflict as error:
        raise HTTPException(409, str(error)) from error
    except ScenarioUnavailable as error:
        raise HTTPException(410, str(error)) from error
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error



@router.post("/{user_id}/explore/recommendations", response_model=Recommendations)
async def recommendations(user_id: UUID, body: RecommendationContext, user: ScopedUser, repo: Repo, request: Request):
    from app.dates import current_date_in_india
    if body.reference_date > current_date_in_india():
        raise HTTPException(422, "Recommendation reference date must not be in the future")
    # ScopedUser has validated ownership. End the read transaction before hosted inference.
    await repo.session.rollback()
    return await request.app.state.explore_recommendations.recommend(
        user_id, body.reference_date, body.language, body.script_style)


@router.post("/{user_id}/explore/look-ahead-recommendations", response_model=LookAheadRecommendations)
async def look_ahead_recommendations(
    user_id: UUID, body: RecommendationContext, user: ScopedUser, repo: Repo, request: Request,
):
    from app.dates import current_date_in_india
    if body.reference_date > current_date_in_india():
        raise HTTPException(422, "Recommendation reference date must not be in the future")
    await repo.session.rollback()
    try:
        return await request.app.state.explore_recommendations.look_ahead_recommend(
            user_id, body.reference_date, body.language, body.script_style)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error


@router.post("/{user_id}/look-back/scenarios/{scenario_id}/presentation", response_model=SimulationArtifact)
async def select_presentation(user_id: UUID, scenario_id: UUID, body: RevisionRequest, user: ScopedUser, repo: Repo, request: Request):
    # Preserve the user check while releasing the read-only scope query transaction.
    await repo.session.rollback()
    try:
        return await request.app.state.conversation.select_scenario_presentation(user_id, scenario_id, body.expected_revision)
    except ScenarioConflict as error:
        raise HTTPException(409, str(error)) from error
    except ScenarioUnavailable as error:
        raise HTTPException(410, str(error)) from error



@router.post("/{user_id}/explore/speech")
async def speak_reply(user_id: UUID, body: SpeechRequest, user: ScopedUser, repo: Repo, request: Request):
    import base64
    import httpx
    from sarvamai.core import ApiError
    await repo.session.rollback()
    gateway = request.app.state.sarvam
    if gateway is None:
        raise HTTPException(503, "Spoken responses are not configured")
    try:
        chunks = await gateway.synthesize(body.text, body.language)
        return {"chunks": [base64.b64encode(chunk).decode("ascii") for chunk in chunks]}
    except (ApiError, httpx.HTTPError, TimeoutError, ValueError) as error:
        raise HTTPException(503, "Unable to play this response. Please try again.") from error
