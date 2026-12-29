from datetime import date
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.categories import category_matches_kind
from app.models import Account, LedgerEntry
from app.models.transactions import LedgerEntryTag, Tag
from app.schemas.transactions import TagCreate, TransactionUpdate


class TransactionManagementService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def tags(self, user_id: UUID) -> list[Tag]:
        return list((await self.session.scalars(
            select(Tag).where(Tag.user_id == user_id).order_by(Tag.normalized_name, Tag.id)
        )).all())

    async def tags_for_entry(self, user_id: UUID, entry_id: UUID) -> list[Tag]:
        return list((await self.session.scalars(select(Tag).join(
            LedgerEntryTag, LedgerEntryTag.tag_id == Tag.id).where(
                Tag.user_id == user_id, LedgerEntryTag.ledger_entry_id == entry_id
            ).order_by(Tag.normalized_name, Tag.id))).all())

    async def create_tag(self, user_id: UUID, request: TagCreate) -> Tag:
        name = request.name
        normalized = name.casefold()
        existing = await self.session.scalar(select(Tag).where(
            Tag.user_id == user_id, Tag.normalized_name == normalized))
        if existing:
            if request.description is not None and existing.description != request.description:
                existing.description = request.description
                await self.session.commit()
                await self.session.refresh(existing)
            return existing
        tag = Tag(user_id=user_id, name=name, description=request.description,
                  normalized_name=normalized)
        self.session.add(tag)
        await self.session.commit()
        await self.session.refresh(tag)
        return tag

    async def list_transactions(self, user_id: UUID, *, search: str = "", account_id: UUID | None = None,
                                kind: str | None = None, category: str | None = None,
                                tag_id: UUID | None = None, start_date: date | None = None,
                                end_date: date | None = None, limit: int = 20, offset: int = 0):
        statement = select(LedgerEntry).join(Account).where(Account.user_id == user_id)
        if account_id:
            statement = statement.where(LedgerEntry.account_id == account_id)
        if kind:
            statement = statement.where(LedgerEntry.kind == kind)
        if category:
            statement = statement.where(LedgerEntry.category == category)
        if tag_id:
            statement = statement.join(LedgerEntryTag).where(LedgerEntryTag.tag_id == tag_id)
        if start_date:
            statement = statement.where(LedgerEntry.occurred_on >= start_date)
        if end_date:
            statement = statement.where(LedgerEntry.occurred_on <= end_date)
        query = search.strip()
        if query:
            pattern = f"%{query}%"
            statement = statement.where(or_(
                LedgerEntry.description.ilike(pattern), LedgerEntry.counterparty_name.ilike(pattern),
                LedgerEntry.category.ilike(pattern), LedgerEntry.transaction_reference.ilike(pattern),
            ))
        count_rows = statement.with_only_columns(LedgerEntry.id).order_by(None).distinct().subquery()
        count_statement = select(func.count()).select_from(count_rows)
        total = int(await self.session.scalar(count_statement) or 0)
        rows = list((await self.session.scalars(statement.distinct().order_by(
            LedgerEntry.occurred_on.desc(), LedgerEntry.id).limit(limit).offset(offset))).all())
        count_base = select(LedgerEntry.kind, func.count(LedgerEntry.id)).join(Account).where(Account.user_id == user_id)
        if account_id:
            count_base = count_base.where(LedgerEntry.account_id == account_id)
        counts = dict((await self.session.execute(count_base.group_by(LedgerEntry.kind))).all())
        tags_by_entry: dict[UUID, list[Tag]] = {row.id: [] for row in rows}
        if rows:
            assignments = await self.session.execute(select(LedgerEntryTag.ledger_entry_id, Tag).join(
                Tag, Tag.id == LedgerEntryTag.tag_id).where(LedgerEntryTag.ledger_entry_id.in_(tags_by_entry)))
            for entry_id, tag in assignments:
                tags_by_entry[entry_id].append(tag)
        items = [{
            "id": row.id, "account_id": row.account_id, "occurred_on": row.occurred_on,
            "amount_paise": row.amount_paise, "kind": row.kind, "category": row.category,
            "description": row.description, "counterparty_name": row.counterparty_name,
            "payment_channel": row.payment_channel, "transaction_reference": row.transaction_reference,
            "tags": tags_by_entry[row.id],
        } for row in rows]
        return {"items": items, "total": total, "income_count": counts.get("income", 0),
                "expense_count": counts.get("expense", 0), "transfer_count": counts.get("transfer", 0)}

    async def update(self, user_id: UUID, entry_id: UUID, request: TransactionUpdate):
        row = await self.session.scalar(select(LedgerEntry).join(Account).where(
            LedgerEntry.id == entry_id, Account.user_id == user_id))
        if row is None:
            raise LookupError("Transaction not found")
        if "category" in request.model_fields_set:
            if not category_matches_kind(request.category, row.kind):
                raise ValueError("Choose a category that matches this transaction type")
            row.category = request.category
        if "tag_ids" in request.model_fields_set:
            ids = set(request.tag_ids)
            owned = set((await self.session.scalars(select(Tag.id).where(
                Tag.user_id == user_id, Tag.id.in_(ids)))).all()) if ids else set()
            if owned != ids:
                raise LookupError("One or more tags were not found")
            await self.session.execute(LedgerEntryTag.__table__.delete().where(
                LedgerEntryTag.ledger_entry_id == entry_id))
            self.session.add_all(LedgerEntryTag(ledger_entry_id=entry_id, tag_id=tag_id) for tag_id in ids)
        await self.session.commit()
        return row

