# DocuMind AI

**Your Documents. One Intelligent Knowledge Space.**

AI-powered document Q&A: upload PDF, DOCX, or TXT files, ask questions in plain
English, and get grounded answers with page-level citations. No login — the
shared demo workspace lets visitors try the app immediately.

## Stack
Next.js · FastAPI · LangChain · LangGraph · Gemini Embeddings · Neon PostgreSQL
+ pgvector · Tailwind CSS · TanStack Query

## Quick Start

```bash
# Backend
cd apps/backend && pip install -r requirements.txt
cp .env.example .env          # fill DATABASE_URL, GEMINI_API_KEY, SESSION_SECRET
alembic upgrade head && python -m app.scripts.seed_demo
uvicorn app.main:app --reload --port 8000

# Frontend
cd apps/frontend && npm install && npm run dev