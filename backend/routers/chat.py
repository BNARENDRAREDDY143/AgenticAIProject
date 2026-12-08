import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db_manager import get_db
from models import ChatMessage, Paper
from schemas import ChatRequest
from agents.research_agent import run
from services.rag_service import retrieve
from services.llm_service import model_name
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/api/chat", tags=["Research chat"])

@router.post("")
def chat(payload: ChatRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.paper_ids:
        papers = db.query(Paper).filter(Paper.id.in_(payload.paper_ids), Paper.owner_id == user.id).all()
        if len(papers) != len(set(payload.paper_ids)): raise HTTPException(404, "One or more selected papers were not found.")
        try:
            docs = retrieve(payload.question, payload.paper_ids)
        except Exception as exc:
            raise HTTPException(503, "Semantic search is unavailable. Confirm Ollama and Nomic Embed Text are running.") from exc
        if not docs or (docs[0]["distance"] is not None and docs[0]["distance"] > 1.25):
            answer = "The selected uploaded papers do not contain enough indexed evidence to answer that question."
            result = {"tool": "question_answering", "answer": answer}
        else:
            context = "\n\n".join(f"[Source: {d['title']}, page {d['page']}]\n{d['content']}" for d in docs)
            result = run(payload.question, context)
        sources = [{"paper_id": d["paper_id"], "title": d["title"], "page": d["page"]} for d in (docs if result["answer"] != "The selected uploaded papers do not contain enough indexed evidence to answer that question." else [])]
    else:
        raise HTTPException(422, "Select one or more uploaded papers so the assistant can answer from research evidence.")
    db.add(ChatMessage(owner_id=user.id, question=payload.question, answer=result["answer"], selected_model=model_name(), paper_ids=json.dumps(payload.paper_ids)))
    db.commit()
    return {**result, "sources": sources, "model": model_name()}

@router.get("/history")
def history(limit: int = 100, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(ChatMessage).filter_by(owner_id=user.id).order_by(ChatMessage.created_at.desc()).limit(min(limit, 200)).all()
    return [{"id": r.id, "question": r.question, "answer": r.answer, "model": r.selected_model, "paper_ids": json.loads(r.paper_ids), "created_at": r.created_at.isoformat()} for r in reversed(rows)]

@router.delete("/history")
def clear_history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db.query(ChatMessage).filter_by(owner_id=user.id).delete(); db.commit(); return {"cleared": True}
