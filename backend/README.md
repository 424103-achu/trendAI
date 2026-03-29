# Backend — FastAPI + LangGraph

## Stack
| Component | Tool |
|---|---|
| API framework | FastAPI |
| Agent orchestration | LangGraph |
| LLM | Ollama → `mistral:7b-instruct-q4_K_M` |
| Database | PostgreSQL 16 + pgvector |
| Background jobs | ARQ (Redis-backed) |
| Auth | JWT (`python-jose` + `passlib/bcrypt`) |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` (CPU) |

## Folder structure
```
backend/
├── main.py              # FastAPI app entry point
├── config/settings.py   # All config loaded from .env
├── api/
│   ├── routes.py        # All HTTP endpoints
│   └── auth.py          # JWT helpers
├── agents/              # One file per LangGraph agent
├── graph/workflow.py    # LangGraph pipeline definition
├── database/
│   ├── models.py        # SQLAlchemy ORM models
│   ├── schemas.py       # Pydantic request/response schemas
│   └── db.py            # DB session factory
├── services/
│   ├── ollama_service.py   # All LLM calls
│   └── embedding_service.py
├── workers/trend_jobs.py   # ARQ background worker
└── utils/logger.py
```

## Local dev (without Docker)
```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium --with-deps

# Copy env
cp ../.env.example ../.env
# Edit .env with your values

uvicorn main:app --reload --port 8000
```

## API docs
Available at http://localhost:8000/docs (development only)

## Running the worker separately
```bash
arq workers.trend_jobs.WorkerSettings
```

## Trigger a pipeline run manually
```bash
curl -X POST http://localhost:8000/api/pipeline/run \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```
