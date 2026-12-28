"""User-scoped transaction management and statement import review."""
from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request

from app.api.financial import Repo, ScopedUser
from app.schemas.transactions import (
    ApproveImport, ImportRowRead, ImportRowUpdate, StatementImportRead,
    TagCreate, TagRead, TransactionManagedRead, TransactionPage, TransactionUpdate,
)
from app.services.transactions import TransactionManagementService

router = APIRouter(prefix="/users", tags=["Transactions"])


@router.get("/{user_id}/transaction-tags", response_model=list[TagRead])
async def list_tags(user: ScopedUser, repo: Repo):
    return await TransactionManagementService(repo.session).tags(user.id)


@router.post("/{user_id}/transaction-tags", response_model=TagRead, status_code=201)
async def create_tag(user: ScopedUser, repo: Repo, body: TagCreate):
    return await TransactionManagementService(repo.session).create_tag(user.id, body)


@router.get("/{user_id}/managed-transactions", response_model=TransactionPage)
async def managed_transactions(
    user: ScopedUser, repo: Repo,
    search: Annotated[str, Query(max_length=120)] = "",
    account_id: UUID | None = None,
    kind: Literal["income", "expense", "transfer", "adjustment"] | None = None,
    category: Annotated[str | None, Query(max_length=64)] = None,
    tag_id: UUID | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(422, "start_date must be on or before end_date")
    if account_id and await repo.account(user.id, account_id) is None:
        raise HTTPException(404, "Account not found")
    return await TransactionManagementService(repo.session).list_transactions(
        user.id, search=search, account_id=account_id, kind=kind, category=category,
        tag_id=tag_id, start_date=start_date, end_date=end_date, limit=limit, offset=offset,
    )


@router.patch("/{user_id}/transactions/{entry_id}", response_model=TransactionManagedRead)
async def update_transaction(user: ScopedUser, repo: Repo, entry_id: UUID, body: TransactionUpdate):
    try:
        row = await TransactionManagementService(repo.session).update(user.id, entry_id, body)
        tags = await TransactionManagementService(repo.session).tags_for_entry(user.id, entry_id)
        return {"id": row.id, "account_id": row.account_id, "occurred_on": row.occurred_on,
                "amount_paise": row.amount_paise, "kind": row.kind, "category": row.category,
                "description": row.description, "counterparty_name": row.counterparty_name,
                "payment_channel": row.payment_channel, "transaction_reference": row.transaction_reference,
                "tags": tags}
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@router.post("/{user_id}/statement-imports", status_code=202)
async def create_statement_import(
    user: ScopedUser, request: Request,
    language: Annotated[str, Query(pattern=r"^(en|hi|bn|gu|kn|ml|mr|od|pa|ta|te)-IN$")] = "en-IN",
):
    service = request.app.state.statement_imports
    if service.doc_ai is None:
        raise HTTPException(503, "Statement extraction is not configured.")
    content_type = request.headers.get("content-type", "").split(";")[0].lower()
    if content_type != "application/pdf":
        raise HTTPException(415, "Upload a PDF bank statement.")
    filename = request.headers.get("x-filename", "bank-statement.pdf")
    if len(filename) > 255:
        raise HTTPException(422, "The file name is too long.")
    content = bytearray()
    async for chunk in request.stream():
        if len(content) + len(chunk) > 20 * 1024 * 1024:
            raise HTTPException(413, "This statement is too large. Upload a PDF under 20 MB.")
        content.extend(chunk)
    if not content or not bytes(content).startswith(b"%PDF-"):
        raise HTTPException(422, "The uploaded file is not a readable PDF.")
    job = await service.submit(user.id, filename, content_type, bytes(content), language)
    return {"id": str(job.id), "status": job.status}


@router.get("/{user_id}/statement-imports/{job_id}", response_model=StatementImportRead)
async def read_statement_import(user: ScopedUser, request: Request, job_id: UUID,
                                account_id: UUID | None = None):
    try:
        return await request.app.state.statement_imports.read(user.id, job_id, account_id)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error


@router.patch("/{user_id}/statement-imports/{job_id}/rows/{row_id}", response_model=ImportRowRead)
async def update_statement_row(user: ScopedUser, request: Request, job_id: UUID,
                               row_id: UUID, body: ImportRowUpdate):
    try:
        await request.app.state.statement_imports.update_row(user.id, job_id, row_id, body)
        details = await request.app.state.statement_imports.read(user.id, job_id)
        return next(row for row in details["rows"] if row["id"] == row_id)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@router.post("/{user_id}/statement-imports/{job_id}/approve")
async def approve_statement_rows(user: ScopedUser, request: Request, job_id: UUID, body: ApproveImport):
    try:
        return await request.app.state.statement_imports.approve(user.id, job_id, body)
    except LookupError as error:
        raise HTTPException(404, str(error)) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error

