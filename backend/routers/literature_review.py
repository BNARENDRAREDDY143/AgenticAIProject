from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db_manager import get_db
from models import Paper
from schemas import AnalysisRequest
from agents.research_agent import run
from routers.analysis import context_for
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/api/literature-review", tags=["Literature review"])

@router.post("/generate")
def generate_review(payload: AnalysisRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    papers = db.query(Paper).filter(Paper.id.in_(payload.paper_ids), Paper.owner_id == user.id).all()
    if len(papers) != len(set(payload.paper_ids)):
        raise HTTPException(404, "One or more selected papers were not found.")
    result = run("draft a literature review", context_for(papers, db), topic=payload.topic)
    return {**result, "paper_ids": payload.paper_ids, "metadata_note": "Citations are limited to uploaded paper records; unavailable bibliographic data is marked Not found."}
