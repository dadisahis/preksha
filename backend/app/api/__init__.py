from fastapi import APIRouter

from app.api.conversation import router as conversation_router
from app.api.financial import router as financial_router

from app.api.audio import router as audio_router

router = APIRouter(prefix="/api")
router.include_router(financial_router)
router.include_router(conversation_router)

router.include_router(audio_router)

from app.api.look_back import router as look_back_router
router.include_router(look_back_router)
from app.api.look_ahead import router as look_ahead_router
router.include_router(look_ahead_router)

from app.api.transactions import router as transactions_router
router.include_router(transactions_router)
