"""FastAPI application entry point."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from database.db_manager import Base, engine
from sqlalchemy import inspect, text
import models
from routers import auth, papers, analysis, comparison, research_gaps, literature_review, chat, references, analytics, models as model_router
from config import CORS_ORIGINS

Base.metadata.create_all(bind=engine)
with engine.begin() as connection:
    inspector = inspect(connection)
    for table in ("papers", "chat_messages", "research_gaps"):
        if table in inspector.get_table_names() and "owner_id" not in {column["name"] for column in inspector.get_columns(table)}:
            connection.execute(text(f"ALTER TABLE {table} ADD COLUMN owner_id INTEGER REFERENCES users(id)"))
            connection.execute(text(f"CREATE INDEX IF NOT EXISTS ix_{table}_owner_id ON {table}(owner_id)"))
app = FastAPI(title="AI Research Assistant", description="Single-agent research paper analysis, PDF-grounded RAG, and citation-aware tools.", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
for router in (auth.router, papers.router, analysis.router, comparison.router, research_gaps.router, literature_review.router, chat.router, references.router, analytics.router, model_router.router):
    app.include_router(router)

@app.get("/api/health")
def health(): return {"status": "ok", "service": "AI Research Assistant"}

@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception):
    detail = str(exc) if isinstance(exc, RuntimeError) and "Gemini" in str(exc) else "The request could not be completed. Check backend logs and confirm the selected model is available."
    return JSONResponse(status_code=500, content={"detail": detail})
