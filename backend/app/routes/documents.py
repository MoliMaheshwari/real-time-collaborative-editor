from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db import get_db
from app.models import Document, DocumentHistory
from app.schemas import DocumentCreate, DocumentResponse

router = APIRouter(prefix="/docs", tags=["documents"])


@router.post("/create", response_model=DocumentResponse)
async def create_document(
    payload: DocumentCreate,
    db: AsyncSession = Depends(get_db),
):
    doc = Document(content=payload.content)
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    history = DocumentHistory(
        doc_id=doc.id,
        action="Document created",
        snapshot=doc.content,
    )
    db.add(history)
    await db.commit()

    return doc


@router.get("/{doc_id}", response_model=DocumentResponse)
async def get_document(
    doc_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document).where(Document.id == doc_id)
    )
    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    return doc


@router.get("/{doc_id}/history")
async def get_document_history(
    doc_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(DocumentHistory)
        .where(DocumentHistory.doc_id == doc_id)
        .order_by(DocumentHistory.created_at.desc())
        .limit(20)
    )

    history = result.scalars().all()

    return [
        {
            "action": h.action,
            "created_at": h.created_at.isoformat(),
        }
        for h in history
    ]

