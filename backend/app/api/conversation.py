from typing import Annotated
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from sarvamai.core import ApiError

from app.providers.sarvam import StructuredResponseError
from app.schemas.conversation import ConversationRequest, ConversationResponse
from app.services.conversation import ConversationService

router = APIRouter(prefix="/users", tags=["Conversation"])


def conversation_service(request: Request):
    if request.app.state.sarvam is None:
        raise HTTPException(503, "Conversation service is not configured")
    return ConversationService(request.app.state.sarvam, request.app.state.tool_registry,
                               request.app.state.session_factory)


@router.post("/{user_id}/conversation-turns", response_model=ConversationResponse)
async def conversation_turn(user_id: UUID, body: ConversationRequest,
                            service: Annotated[ConversationService, Depends(conversation_service)]):
    try:
        return await service.answer(user_id, body)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except (ValidationError, StructuredResponseError) as error:
        raise HTTPException(502, "The language service could not process this request. Please try again.") from error
    except (httpx.TimeoutException, TimeoutError) as error:
        raise HTTPException(504, "The language service timed out. Please try again.") from error
    except ApiError as error:
        raise HTTPException(502, "The language service is temporarily unavailable.") from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
