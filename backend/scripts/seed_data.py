"""Seed the financial datasets atomically. Repeated runs preserve matching records."""
import asyncio
import argparse
import json
from datetime import date
from pathlib import Path
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.models import Account, AccountBalance, LedgerEntry, PlannedCashFlow, User
from db import database_url, event_loop

DATASET = Path(__file__).resolve().parents[1] / "data/mvp_finances.json"
MODELS = (User, Account, PlannedCashFlow, AccountBalance, LedgerEntry)


def row_values(row: dict) -> dict:
    values = dict(row)
    for name, value in row.items():
        if value is None:
            continue
        if name == "id" or name.endswith("_id"):
            values[name] = UUID(value)
        elif name in ("as_of", "occurred_on", "scheduled_date"):
            values[name] = date.fromisoformat(value)
    return values


async def seed(session: AsyncSession, dataset_path: Path = DATASET) -> int:
    """Caller owns the transaction. Existing conflicting data aborts the seed."""
    data = json.loads(dataset_path.read_text())
    await session.execute(text("SELECT pg_advisory_xact_lock(7182601)"))
    count = 0
    for model in MODELS:
        for row in data[model.__tablename__]:
            values = row_values(row)
            existing = await session.get(model, values["id"])
            if existing is None:
                session.add(model(**values))
            elif any(getattr(existing, name) != value for name, value in values.items()):
                raise ValueError(f"Existing {model.__tablename__} row differs from fixture")
            count += 1
        await session.flush()
    return count


async def main(dataset_path: Path = DATASET):
    engine = create_async_engine(database_url())
    try:
        async with AsyncSession(engine) as session, session.begin():
            count = await seed(session, dataset_path)
        print(f"Verified {count} rows in {engine.url.database}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=("mvp", "spending"), default="mvp")
    args = parser.parse_args()
    selected = DATASET if args.dataset == "mvp" else DATASET.with_name("spending_finances.json")
    with asyncio.Runner(loop_factory=event_loop) as runner:
        runner.run(main(selected))
