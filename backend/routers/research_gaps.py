import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db_manager import get_db
from models import Paper, ResearchGap
from schemas import CompareRequest
from agents.research_agent import run
from routers.analysis import context_for
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/api/research-gaps", tags=["Research gaps"])

@router.post("/analyze")
def analyze(payload: CompareRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    papers = db.query(Paper).filter(Paper.id.in_(payload.paper_ids), Paper.owner_id == user.id).all()
    if len(papers) != len(set(payload.paper_ids)): raise HTTPException(404, "One or more selected papers were not found.")
    result = run("identify evidence-supported research gaps", context_for(papers, db))
    title = "AI-generated candidate research gaps"
    db.add(ResearchGap(owner_id=user.id, title=title, description=result["answer"], evidence="Evidence citations are included in generated analysis.", paper_ids=json.dumps(payload.paper_ids)))
    db.commit()
    return {**result, "paper_ids": payload.paper_ids, "label": "AI-generated candidate gaps; verify manually against the literature."}
