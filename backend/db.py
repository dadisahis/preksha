import asyncio
import os
import sys
from collections.abc import AsyncIterator
from pathlib import Path

from dotenv import dotenv_values
from fastapi import Request
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncSession


def database_url() -> URL:
    local = dotenv_values(Path(__file__).resolve().parent / ".env")
    print(Path(__file__).resolve())
    password = os.environ.get("POSTGRES_PASSWORD") or local.get("POSTGRES_PASSWORD")
    if not password:
        raise RuntimeError("Set POSTGRES_PASSWORD in the environment or project .env")
    return URL.create(
        "postgresql+psycopg", username="preksha", password=password,
        host="127.0.0.1", port=5433, database=os.getenv("PREKSHA_DB", "preksha"),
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
