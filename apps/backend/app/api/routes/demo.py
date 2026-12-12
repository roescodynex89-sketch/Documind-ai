"""Demo workspace endpoints."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.document import Document
from app.models.enums import DocumentType
from app.repositories.document_repo import DocumentRepository
from app.schemas.document import DocumentResponse

router = APIRouter(prefix="/demo", tags=["demo"])


class DemoOverview(BaseModel):
    documents: list[DocumentResponse]
    total_documents: int
    total_chunks: int


class DemoQuestion(BaseModel):
    document: str
    question: str


class DemoQuestionsResponse(BaseModel):
    questions: list[DemoQuestion]


SAMPLE_QUESTIONS: list[DemoQuestion] = [
    DemoQuestion(
        document="technical_docs.txt",
        question="How does the API authenticate requests?",
    ),
    DemoQuestion(
        document="technical_docs.txt",
        question="What database tables does the service use?",
    ),
    DemoQuestion(
        document="rag_docs.txt",
        question="What is the role of embeddings in retrieval?",
    ),
    DemoQuestion(
        document="rag_docs.txt",
        question="How does pgvector cosine similarity work?",
    ),
    DemoQuestion(
        document="business_docs.txt",
        question="What services does the company offer?",
    ),
    DemoQuestion(
        document="business_docs.txt",
        question="Who are the company's target customers?",
    ),
]


@router.get("/overview", response_model=DemoOverview)
async def demo_overview(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DemoOverview:
    repo = DocumentRepository(db)
    stmt = select(Document).where(Document.document_type == DocumentType.DEMO)
    result = await db.execute(stmt)
    docs = list(result.scalars().all())
    return DemoOverview(
        documents=[DocumentResponse.model_validate(d) for d in docs],
        total_documents=len(docs),
        total_chunks=sum(d.total_chunks for d in docs),
    )


@router.get("/questions", response_model=DemoQuestionsResponse)
async def demo_questions() -> DemoQuestionsResponse:
    return DemoQuestionsResponse(questions=SAMPLE_QUESTIONS)