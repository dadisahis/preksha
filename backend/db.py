import os
from collections.abc import Iterator
from functools import lru_cache
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import Session


@lru_cache
def get_engine() -> Engine:
    local = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
    password = os.environ.get("POSTGRES_PASSWORD") or local.get("POSTGRES_PASSWORD")
    if not password:
        raise RuntimeError("Set POSTGRES_PASSWORD in the environment or project .env")
    url = URL.create(
        "postgresql+psycopg", username="preksha", password=password,
        host="127.0.0.1", port=5433, database=os.getenv("PREKSHA_DB", "preksha"),
    )
    return create_engine(url)


def get_session() -> Iterator[Session]:
    """FastAPI dependency for a request-scoped session."""
    with Session(get_engine()) as session:
        yield session
