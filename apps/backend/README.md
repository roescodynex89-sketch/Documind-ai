# DocuMind AI — Backend

AI-powered document Q&A backend. Upload PDF/DOCX/TXT, ask questions, get
grounded answers with page-level citations. FastAPI + Neon Postgres +
pgvector + LangGraph + Google Gemini.

## Stack

- Python 3.12+ / FastAPI / Pydantic v2 / SQLAlchemy 2.x (async)
- Neon PostgreSQL + pgvector (HNSW cosine index)
- Google Gen AI SDK (`gemini-embedding-001`, 1536-dim; `gemini-2.0-flash` for chat)
- LangChain text splitters + LangGraph `StateGraph`
- PyMuPDF / python-docx / charset-normalizer
- Alembic migrations, Pytest, Docker

## Quickstart (local)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Fill DATABASE_URL, GEMINI_API_KEY, SESSION_SECRET

alembic upgrade head
python -m app.scripts.seed_demo
uvicorn app.main:app --reload --port 8000