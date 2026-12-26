from fastapi import APIRouter

from app.api.financial import router as financial_router

router = APIRouter(prefix="/api")
router.include_router(financial_router)
