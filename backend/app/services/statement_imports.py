"""Queued Sarvam Document AI extraction and user-confirmed ledger imports."""
import asyncio
import hashlib
import json
import logging
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import UUID

import httpx
from sarvamai.core import ApiError
from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.categories import TRANSACTION_CATEGORIES, category_matches_kind
from app.models import Account, LedgerEntry
from app.models.transactions import (
    LedgerEntryTag, StatementImport, StatementImportRow, StatementImportRowTag, Tag,
)
from app.schemas.transactions import ApproveImport, ImportRowUpdate

logger = logging.getLogger(__name__)
TERMINAL = {"completed", "partially_completed", "failed", "rejected"}
CONFIDENCE_REVIEW = 0.85

EXTRACT_SCHEMA = {
    "type": "object",
    "properties": {
        "institution_name": {"type": ["string", "null"], "description": "Name of the bank or card issuer printed on the statement."},
        "account_suffix": {"type": ["string", "null"], "description": "Last four digits of the statement account number only; never return a full account number."},
        "transactions": {
            "type": "array",
            "description": "Dated ledger transaction rows only; omit opening/closing balance, totals and page headers.",
            "items": {"type": "object", "properties": {
                "date": {"type": "string", "description": "Transaction date in YYYY-MM-DD format."},
                "description": {"type": "string", "description": "Transaction narration exactly as printed, without the running balance."},
                "amount": {"type": "string", "description": "Positive transaction amount in INR with at most two decimal places, no commas or currency symbol."},
                "direction": {"type": "string", "enum": ["debit", "credit"], "description": "Whether this transaction decreases (debit) or increases (credit) this account's balance."},
                "kind": {"type": "string", "enum": ["income", "expense", "transfer", "adjustment"], "description": "Transaction movement type. Refunds remain expense rows with credit direction."},
                "category": {"type": ["string", "null"], "enum": [*sorted(TRANSACTION_CATEGORIES), None], "description": "Best matching canonical category for an income or expense based on the narration; null when uncertain, a transfer or an adjustment."},
                "counterparty_name": {"type": ["string", "null"], "description": "Merchant, payer or payee if present."},
                "payment_channel": {"type": ["string", "null"], "description": "One of upi, card, neft, imps, rtgs, cash, atm, auto_debit, internal_transfer, other, or null."},
                "reference": {"type": ["string", "null"], "description": "Bank transaction reference or UTR if printed."},
            }, "required": ["date", "description", "amount", "direction", "kind", "category", "counterparty_name", "payment_channel", "reference"], "additionalProperties": False},
        },
    },
    "required": ["institution_name", "account_suffix", "transactions"],
    "additionalProperties": False,
}


def _bank_match(accounts: list[Account], institution: str | None, suffix: str | None) -> Account | None:
    if not institution:
        return None
    target = re.sub(r"[^a-z0-9]", "", institution.casefold())
    matches = []
    for account in accounts:
        current = re.sub(r"[^a-z0-9]", "", (account.institution_name or "").casefold())
        if not current or (target not in current and current not in target):
            continue
        if suffix:
            if account.account_suffix == suffix:
                matches.append(account)
        else:
            matches.append(account)
    return matches[0] if len(matches) == 1 else None


def _annotation_for_row(annotations: dict, index: int) -> tuple[float | None, int | None]:
    node = annotations.get("transactions") if isinstance(annotations, dict) else None
    row = node[index] if isinstance(node, list) and index < len(node) else node
    if not isinstance(row, dict):
        return None, None
    confidences: list[float] = []
    pages: list[int] = []
    fields = row.items() if "confidence" not in row else [("row", row)]
    for _, field in fields:
        if not isinstance(field, dict):
            continue
        confidence = field.get("confidence")
        if isinstance(confidence, (int, float)):
            confidences.append(float(confidence))
        for source in field.get("sources", []) if isinstance(field.get("sources"), list) else []:
            if isinstance(source, dict) and isinstance(source.get("page_num"), int):
                pages.append(source["page_num"])
    confidence = min(confidences) if confidences else None
    return confidence, min(pages) if pages else None


def _parse_money(value) -> int | None:
    if value is None:
        return None
    try:
        amount = Decimal(str(value).replace(",", "").replace("₹", "").strip())
        if not amount.is_finite() or amount <= 0 or amount != amount.quantize(Decimal("0.01")):
            return None
        return int(amount * 100)
    except (InvalidOperation, ValueError):
        return None


def _duplicate_query(account_id: UUID, row: StatementImportRow):
    """Match reference when present on both sides; use narration if one is missing."""
    stored_reference = func.lower(func.trim(func.coalesce(LedgerEntry.transaction_reference, "")))
    stored_description = func.lower(func.trim(func.coalesce(LedgerEntry.description, "")))
    reference = (row.transaction_reference or "").strip().casefold()
    description = row.description.strip().casefold()
    if reference:
        identity = or_(stored_reference == reference,
                       and_(stored_reference == "", stored_description == description))
    else:
        identity = stored_description == description
    return select(LedgerEntry.id).where(
        LedgerEntry.account_id == account_id,
        LedgerEntry.occurred_on == row.occurred_on,
        LedgerEntry.amount_paise == row.amount_paise,
        LedgerEntry.kind == row.kind,
        identity,
    ).limit(1)


class StatementImportService:
    def __init__(self, session_factory, doc_ai):
        self.factory = session_factory
        self.doc_ai = doc_ai
        self._worker_task: asyncio.Task | None = None

    async def submit(self, user_id: UUID, filename: str, content_type: str, content: bytes, language: str) -> StatementImport:
        digest = hashlib.sha256(content).hexdigest()
        safe_name = Path(filename).name[:255] or "bank-statement.pdf"
        async with self.factory() as session:
            existing = await session.scalar(select(StatementImport).where(
                StatementImport.user_id == user_id,
                StatementImport.file_sha256 == digest,
                StatementImport.status.in_(("submitting", "processing", "review", "completed")),
            ).order_by(StatementImport.created_at.desc()))
            if existing:
                return existing
            job = StatementImport(user_id=user_id, status="submitting", original_filename=safe_name,
                                  file_sha256=digest, upload_content=content, language=language)
            session.add(job)
            await session.commit()
            await session.refresh(job)
            job_id = job.id
        async with self.factory() as session:
            return await session.get(StatementImport, job_id)

    async def start_worker(self) -> asyncio.Task:
        async with self.factory() as session:
            interrupted = list((await session.scalars(select(StatementImport).where(
                StatementImport.status == "submitting", StatementImport.upload_content.is_(None),
                StatementImport.sarvam_job_id.is_(None)))).all())
            for job in interrupted:
                job.status = "failed"
                job.error_message = "Upload was interrupted before document processing began. Please upload it again."
            await session.commit()
        self._worker_task = asyncio.create_task(self._worker(), name="statement-import-worker")
        return self._worker_task

    async def _worker(self):
        while True:
            try:
                await self.process_pending()
            except asyncio.CancelledError:
                raise
            except Exception as error:
                logger.warning("Statement import worker iteration failed: %s", type(error).__name__)
            await asyncio.sleep(5)

    async def process_pending(self):
        async with self.factory() as session:
            queued_ids = list((await session.scalars(select(StatementImport.id).where(
                StatementImport.status == "submitting", StatementImport.upload_content.is_not(None)
            ).order_by(StatementImport.created_at).limit(4))).all())
            job_ids = list((await session.scalars(select(StatementImport.id).where(
                StatementImport.status == "processing", StatementImport.sarvam_job_id.is_not(None)
            ).order_by(StatementImport.created_at).limit(8))).all())
        for job_id in queued_ids:
            await self._submit(job_id)
        for job_id in job_ids:
            await self._poll(job_id)

    async def _submit(self, job_id: UUID):
        async with self.factory() as session:
            job = await session.get(StatementImport, job_id)
            if not job or job.status != "submitting" or not job.upload_content:
                return
            filename, language, content = job.original_filename, job.language, bytes(job.upload_content)
        try:
            provider = await self.doc_ai.extract(
                file=[(filename, content, "application/pdf")], schema=json.dumps(EXTRACT_SCHEMA),
                language=language, output_format="json", idempotency_key=str(job_id),
            )
            async with self.factory() as session:
                job = await session.scalar(select(StatementImport).where(
                    StatementImport.id == job_id).with_for_update())
                if job and job.status == "submitting":
                    job.sarvam_job_id = provider.job_id
                    job.upload_content = None
                    job.status = "processing"
                    await session.commit()
        except asyncio.CancelledError:
            raise
        except Exception as error:
            logger.warning("Statement import submit failed: %s", type(error).__name__)
            async with self.factory() as session:
                job = await session.get(StatementImport, job_id)
                if job and job.status == "submitting":
                    job.status = "failed"
                    job.upload_content = None
                    job.error_message = "Sarvam could not accept this document. Please check it and upload again."
                    await session.commit()

    async def _poll(self, job_id: UUID):
        async with self.factory() as session:
            job = await session.get(StatementImport, job_id)
            if not job or job.status != "processing" or not job.sarvam_job_id:
                return
            provider_job_id = job.sarvam_job_id
        try:
            status = await self.doc_ai.get_status(job_id=provider_job_id)
            if status.status not in TERMINAL:
                return
            if status.status not in ("completed", "partially_completed"):
                async with self.factory() as session:
                    job = await session.get(StatementImport, job_id)
                    if job and job.status == "processing":
                        job.status = "failed"
                        job.error_message = "Document extraction did not complete. Please upload the statement again."
                        await session.commit()
                return
            result = await self.doc_ai.get_results(job_id=provider_job_id)
            await self._save_extraction(job_id, result.result, result.annotations)
        except asyncio.CancelledError:
            raise
        except (ApiError, httpx.HTTPError, TimeoutError, ValueError) as error:
            logger.warning("Statement import provider check failed: %s", type(error).__name__)

    async def _save_extraction(self, job_id: UUID, result: dict, annotations: dict):
        raw_rows = result.get("transactions", [])
        if not isinstance(raw_rows, list):
            raw_rows = []
        institution = result.get("institution_name")
        suffix = result.get("account_suffix")
        suffix = re.sub(r"\D", "", suffix)[-4:] if isinstance(suffix, str) and suffix.strip() else None
        async with self.factory() as session:
            job = await session.get(StatementImport, job_id, with_for_update=True)
            if not job or job.status != "processing":
                return
            accounts = list((await session.scalars(select(Account).where(
                Account.user_id == job.user_id, Account.kind.in_(("bank", "credit_card")),
                Account.currency_code == "INR"))).all())
            matched = _bank_match(accounts, institution, suffix)
            job.institution_name = str(institution)[:160] if institution else None
            job.account_suffix = suffix
            job.account_id = matched.id if matched else None
            saved_rows = 0
            for index, raw in enumerate(raw_rows[:1000]):
                if not isinstance(raw, dict):
                    continue
                try:
                    occurred = date.fromisoformat(str(raw.get("date", "")))
                except ValueError:
                    occurred = None
                amount = _parse_money(raw.get("amount"))
                direction = raw.get("direction")
                if amount is not None and direction == "debit":
                    amount = -amount
                kind = raw.get("kind") if raw.get("kind") in {"income", "expense", "transfer", "adjustment"} else None
                description = str(raw.get("description") or "Unclear transaction description").strip()[:1000]
                category = raw.get("category") if raw.get("category") in TRANSACTION_CATEGORIES else None
                if not category_matches_kind(category, kind):
                    category = None
                confidence, source_page = _annotation_for_row(annotations or {}, index)
                complete = occurred is not None and amount is not None and kind is not None
                ready = complete and confidence is not None and confidence >= CONFIDENCE_REVIEW
                session.add(StatementImportRow(
                    import_id=job.id, row_index=index, occurred_on=occurred, amount_paise=amount,
                    kind=kind, description=description,
                    counterparty_name=(str(raw["counterparty_name"])[:240] if raw.get("counterparty_name") else None),
                    payment_channel=(raw.get("payment_channel") if raw.get("payment_channel") in {
                        "upi", "card", "neft", "imps", "rtgs", "cash", "atm", "auto_debit", "internal_transfer", "other"
                    } else None),
                    transaction_reference=(str(raw["reference"])[:128] if raw.get("reference") else None),
                    category=category, confidence=confidence, source_page=source_page,
                    status="ready" if ready else "review",
                ))
                saved_rows += 1
            if not saved_rows:
                job.status = "failed"
                job.error_message = "No transaction rows were found in this statement."
            else:
                job.status = "review"
            await session.commit()

    async def read(self, user_id: UUID, job_id: UUID, account_id: UUID | None = None) -> dict:
        async with self.factory() as session:
            job = await session.scalar(select(StatementImport).where(
                StatementImport.id == job_id, StatementImport.user_id == user_id))
            if job is None:
                raise LookupError("Statement import not found")
            matched_account_id = job.account_id or account_id
            if matched_account_id is not None and await session.scalar(select(Account.id).where(
                Account.id == matched_account_id, Account.user_id == user_id,
                Account.kind.in_(("bank", "credit_card")), Account.currency_code == "INR")) is None:
                raise LookupError("Choose one of your INR bank or credit-card accounts")
            rows = list((await session.scalars(select(StatementImportRow).where(
                StatementImportRow.import_id == job_id).order_by(StatementImportRow.row_index))).all())
            tag_rows = await session.execute(select(StatementImportRowTag.row_id, Tag).join(
                Tag, Tag.id == StatementImportRowTag.tag_id).where(
                    StatementImportRowTag.row_id.in_([row.id for row in rows]), Tag.user_id == user_id
                )) if rows else []
            tags_by_row: dict[UUID, list[Tag]] = {row.id: [] for row in rows}
            for row_id, tag in tag_rows:
                tags_by_row[row_id].append(tag)
            items = []
            for row in rows:
                duplicate = False
                if matched_account_id and row.occurred_on and row.amount_paise is not None:
                    duplicate = await session.scalar(_duplicate_query(matched_account_id, row)) is not None
                items.append({
                    "id": row.id, "row_index": row.row_index, "occurred_on": row.occurred_on,
                    "amount_paise": row.amount_paise, "kind": row.kind, "description": row.description,
                    "counterparty_name": row.counterparty_name, "payment_channel": row.payment_channel,
                    "transaction_reference": row.transaction_reference, "category": row.category,
                    "confidence": row.confidence, "source_page": row.source_page, "status": row.status,
                    "duplicate": duplicate or row.status == "duplicate", "tags": tags_by_row[row.id],
                })
            return {
                "id": job.id, "status": job.status, "original_filename": job.original_filename,
                "language": job.language, "institution_name": job.institution_name,
                "account_suffix": job.account_suffix, "account_id": job.account_id,
                "error_message": job.error_message, "created_at": job.created_at, "rows": items,
            }

    async def update_row(self, user_id: UUID, job_id: UUID, row_id: UUID, request: ImportRowUpdate):
        async with self.factory() as session:
            job = await session.scalar(select(StatementImport).where(
                StatementImport.id == job_id, StatementImport.user_id == user_id))
            row = await session.scalar(select(StatementImportRow).where(
                StatementImportRow.id == row_id, StatementImportRow.import_id == job_id))
            if job is None or row is None:
                raise LookupError("Statement row not found")
            if job.status != "review" or row.status in ("added", "duplicate"):
                raise ValueError("This statement row can no longer be edited")
            next_kind = request.kind if "kind" in request.model_fields_set else row.kind
            next_category = request.category if "category" in request.model_fields_set else row.category
            if not category_matches_kind(next_category, next_kind):
                raise ValueError("Choose a category that matches this transaction type")
            for field in ("occurred_on", "amount_paise", "kind", "description", "category"):
                if field in request.model_fields_set:
                    setattr(row, field, getattr(request, field))
            if "tag_ids" in request.model_fields_set:
                ids = set(request.tag_ids)
                owned = set((await session.scalars(select(Tag.id).where(
                    Tag.user_id == user_id, Tag.id.in_(ids)))).all()) if ids else set()
                if owned != ids:
                    raise LookupError("One or more tags were not found")
                await session.execute(StatementImportRowTag.__table__.delete().where(
                    StatementImportRowTag.row_id == row.id))
                session.add_all(StatementImportRowTag(row_id=row.id, tag_id=tag_id) for tag_id in ids)
            if request.reviewed and row.occurred_on and row.amount_paise and row.kind:
                row.status = "ready"
            else:
                row.status = "invalid" if not row.occurred_on or row.amount_paise is None or not row.kind else "review"
            await session.commit()
            return row

    async def approve(self, user_id: UUID, job_id: UUID, request: ApproveImport) -> dict:
        async with self.factory() as session:
            job = await session.scalar(select(StatementImport).where(
                StatementImport.id == job_id, StatementImport.user_id == user_id).with_for_update())
            account = await session.scalar(select(Account).where(
                Account.id == request.account_id, Account.user_id == user_id,
                Account.kind.in_(("bank", "credit_card")), Account.currency_code == "INR"))
            if job is None:
                raise LookupError("Statement import not found")
            if job.status != "review":
                raise ValueError("This statement is not ready to approve")
            if account is None:
                raise LookupError("Choose one of your INR bank or credit-card accounts")
            if job.account_id and job.account_id != account.id:
                raise ValueError("Choose the account matched to this statement or review the match first")
            rows = list((await session.scalars(select(StatementImportRow).where(
                StatementImportRow.import_id == job_id,
                StatementImportRow.id.in_(set(request.row_ids))).order_by(StatementImportRow.row_index)
            )).all())
            if len(rows) != len(set(request.row_ids)):
                raise LookupError("One or more statement rows were not found")
            if any(row.status != "ready" or row.occurred_on is None or row.amount_paise is None or row.kind is None for row in rows):
                raise ValueError("Review or correct every selected row before adding it")
            added = duplicates = 0
            for row in rows:
                duplicate_id = await session.scalar(_duplicate_query(account.id, row))
                if duplicate_id:
                    row.status = "duplicate"
                    duplicates += 1
                    continue
                entry = LedgerEntry(
                    account_id=account.id, occurred_on=row.occurred_on, amount_paise=row.amount_paise,
                    kind=row.kind, category=row.category, description=row.description,
                    counterparty_name=row.counterparty_name, payment_channel=row.payment_channel,
                    transaction_reference=row.transaction_reference,
                )
                session.add(entry)
                await session.flush()
                row.ledger_entry_id = entry.id
                row.status = "added"
                tags = list((await session.scalars(select(StatementImportRowTag.tag_id).where(
                    StatementImportRowTag.row_id == row.id))).all())
                session.add_all(LedgerEntryTag(ledger_entry_id=entry.id, tag_id=tag_id) for tag_id in tags)
                added += 1
            job.account_id = account.id
            if job.account_suffix and not account.account_suffix:
                account.account_suffix = job.account_suffix
            remaining = await session.scalar(select(func.count(StatementImportRow.id)).where(
                StatementImportRow.import_id == job.id,
                StatementImportRow.status.not_in(("added", "duplicate"))))
            job.status = "completed" if not remaining else "review"
            await session.commit()
            return {"job_id": job.id, "added": added, "duplicates": duplicates, "status": job.status}

