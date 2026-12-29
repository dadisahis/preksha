"""Scoped, read-only Look Ahead simulations."""
from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.api.financial import Repo, ScopedUser
from app.schemas.look_ahead import LookAheadRequest, LookAheadResult
from app.services.look_ahead import LookAheadService

router = APIRouter(prefix="/users", tags=["Look Ahead"])


@router.post("/{user_id}/look-ahead", response_model=LookAheadResult)
async def look_ahead(user_id: UUID, body: LookAheadRequest, repo: Repo, user: ScopedUser):
    try:
        return await LookAheadService(repo).run(user_id, body)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
