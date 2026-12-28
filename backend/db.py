import asyncio
import os
import sys
from collections.abc import AsyncIterator
from pathlib import Path

from dotenv import dotenv_values
from fastapi import Request
from sqlalchemy import URL, make_url
from sqlalchemy.ext.asyncio import AsyncSession


def database_url() -> URL:
    """Use an explicit deployment/Neon URL, retaining local Docker defaults."""
    local = dotenv_values(Path(__file__).resolve().parent / ".env")
    configured = os.environ.get("DATABASE_URL") or local.get("DATABASE_URL")
    if configured:
        parsed = make_url(configured)
        if parsed.drivername in ("postgres", "postgresql", "postgresql+asyncpg", "postgresql+psycopg"):
            return parsed.set(drivername="postgresql+psycopg")
        raise RuntimeError("DATABASE_URL must use PostgreSQL")
    password = os.environ.get("POSTGRES_PASSWORD") or local.get("POSTGRES_PASSWORD")
    if not password:
        raise RuntimeError("Set DATABASE_URL or POSTGRES_PASSWORD in backend/.env")
    return URL.create(
        "postgresql+psycopg", username="preksha", password=password,
        host="127.0.0.1", port=5433, database=os.getenv("PREKSHA_DB", local.get("PREKSHA_DB", "preksha")),
    )

def event_loop() -> asyncio.AbstractEventLoop:
    """Psycopg requires SelectorEventLoop on Windows."""
    if sys.platform == "win32":
        return asyncio.SelectorEventLoop()
    return asyncio.new_event_loop()


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    """One session per request. Services own explicit transaction boundaries."""
    async with request.app.state.session_factory() as session:
        yield session
