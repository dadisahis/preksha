from typing import Annotated
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from sarvamai.core import ApiError

from app.providers.sarvam import StructuredResponseError
from app.schemas.conversation import ConversationRequest, ConversationResponse
from app.services.conversation import ConversationService, InvalidAccountSelection, ScenarioConflict, ScenarioUnavailable

router = APIRouter(prefix="/users", tags=["Conversation"])


def conversation_service(request: Request):
    if request.app.state.sarvam is None:
        raise HTTPException(503, "Conversation service is not configured")
    return request.app.state.conversation


@router.post("/{user_id}/conversation-turns", response_model=ConversationResponse)
async def conversation_turn(user_id: UUID, body: ConversationRequest,
                            service: Annotated[ConversationService, Depends(conversation_service)]):
    try:
        return await service.answer(user_id, body)
    except ScenarioConflict as error:
        raise HTTPException(409, str(error)) from error
    except ScenarioUnavailable as error:
        raise HTTPException(410, str(error)) from error
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except StructuredResponseError as error:
        raise HTTPException(502, "The language service could not process this request. Please try again.") from error
    except (httpx.TimeoutException, TimeoutError) as error:
        raise HTTPException(504, "The language service timed out. Please try again.") from error
    except httpx.TransportError as error:
        raise HTTPException(503, "The language service is temporarily unavailable.") from error
    except ApiError as error:
        if error.status_code in (408, 504):
            raise HTTPException(504, "The language service timed out. Please try again.") from error
        if error.status_code in (None, 429, 500, 502, 503):
            raise HTTPException(503, "The language service is temporarily unavailable.") from error
        stage = getattr(error, "preksha_stage", "conversation").replace("_", " ")
        raise HTTPException(502, f"The provider rejected the {stage} request (upstream HTTP {error.status_code}).") from error
    except InvalidAccountSelection as error:
        raise HTTPException(422, str(error)) from error
