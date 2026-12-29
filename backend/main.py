import asyncio
import os
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from dotenv import dotenv_values
from fastapi import FastAPI
from sarvamai import AsyncSarvamAI
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from fastapi.middleware.cors import CORSMiddleware

from app.api import router
from app.rate_limit import DemoRateLimitMiddleware
from app.services.conversation import ConversationService
from app.services.explore import ExploreRecommendations
from app.services.scenario_presentation import ScenarioPresentationService
from app.services.statement_imports import StatementImportService
from app.providers.sarvam import SarvamGateway
from app.tools.look_back import LookBackTool
from app.tools.report import ReportTool
from app.tools.visualization import RenderVisualizationTool
from app.tools.registry import ToolRegistry
from app.tools.spending import SpendingSummaryTool
from app.tools.breakdown import SpendingBreakdownTool
from app.tools.dates import ResolveDateRangeTool
from db import database_url


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_async_engine(database_url(), pool_pre_ping=True)
    app.state.session_factory = async_sessionmaker(engine, expire_on_commit=False)
    app.state.tool_registry = ToolRegistry([LookBackTool(app.state.session_factory), RenderVisualizationTool(), ReportTool(app.state.session_factory), SpendingBreakdownTool(app.state.session_factory), ResolveDateRangeTool(), SpendingSummaryTool(app.state.session_factory)])
    try:
        async with httpx.AsyncClient(timeout=45) as http_client:
            local = dotenv_values(Path(__file__).parent.resolve() / ".env")
            key = os.getenv("SARVAM_API_KEY") or local.get("SARVAM_API_KEY")
            app.state.sarvam = None
            if key:
                client = AsyncSarvamAI(api_subscription_key=key, httpx_client=http_client)
                planner = os.getenv("SARVAM_PLANNER_MODEL", local.get("SARVAM_PLANNER_MODEL", "glm5.3-flash"))
                extractor = os.getenv("SARVAM_DATE_MODEL", local.get("SARVAM_DATE_MODEL", "glm5.3-flash"))
                # An explicitly empty setting restores the original 105B V1 route.
                planner = (planner or "").strip()
                extractor = (extractor or "").strip()
                app.state.sarvam = SarvamGateway(
                    client, task_models={key: model for key, model in
                        (("planning", planner), ("date_extraction", extractor)) if model},
                )
            app.state.conversation = ConversationService(
                app.state.sarvam, app.state.tool_registry, app.state.session_factory,
                presentation_service=ScenarioPresentationService(app.state.sarvam))
            app.state.explore_recommendations = ExploreRecommendations(app.state.session_factory, app.state.sarvam)
            app.state.statement_imports = StatementImportService(
                app.state.session_factory, app.state.sarvam.client.doc_ai if app.state.sarvam else None,
            )
            worker = await app.state.statement_imports.start_worker()
            try:
                yield
            finally:
                worker.cancel()
                try:
                    await worker
                except asyncio.CancelledError:
                    pass
    finally:
        await engine.dispose()


app = FastAPI(title="Preksha", lifespan=lifespan)
app.add_middleware(DemoRateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, loop="db:event_loop")
