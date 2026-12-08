from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from database.db_manager import get_db
from models import Paper, PaperAnalysis
from schemas import AnalysisRequest
from agents.research_agent import run
from services.export_service import pdf_bytes
from services.rag_service import paper_documents
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/api/analyze", tags=["Paper analysis"])

def context_for(papers, db):
    parts = []
    for paper in papers:
        parts.append(f"\n### Paper: {paper.title}; Authors: {paper.authors}; Year: {paper.publication_year}; DOI: {paper.doi}")
    try:
        documents = paper_documents([p.id for p in papers])
    except Exception as exc:
        raise HTTPException(503, "The vector index is unavailable. Re-index the paper and confirm Nomic Embed Text is running.") from exc
    # Keep analysis prompts responsive on local models while sampling passages
    # across the full length of every selected paper.
    by_paper = {paper.id: [] for paper in papers}
    for doc in documents:
        by_paper.setdefault(doc.metadata.get("paper_id"), []).append(doc)
    sampled_documents = []
    for paper in papers:
        paper_docs = by_paper.get(paper.id, [])
        sample_count = min(len(paper_docs), 10)
        if sample_count:
            indexes = sorted({round(i * (len(paper_docs) - 1) / max(sample_count - 1, 1)) for i in range(sample_count)})
            sampled_documents.extend(paper_docs[i] for i in indexes)
    for doc in sampled_documents:
        parts.append(f"\n[Paper: {doc.metadata.get('title')}, page {doc.metadata.get('page')}]\n{doc.page_content}")
    if len(sampled_documents) < len(documents):
        parts.append("\n[Note: passages are sampled evenly across each selected paper to fit local model context limits.]")
    return "\n".join(parts)

def selected(ids, db, user, at_least=1):
    if len(ids) < at_least: raise HTTPException(422, f"Select at least {at_least} paper(s).")
    papers = db.query(Paper).filter(Paper.id.in_(ids), Paper.owner_id == user.id).all()
    if len(papers) != len(set(ids)): raise HTTPException(404, "One or more selected papers were not found.")
    return papers

@router.post("/summary")
def summary(payload: AnalysisRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    papers = selected(payload.paper_ids, db, user)
    result = run("summarize the research paper", context_for(papers, db), payload.mode)
    for paper in papers: db.add(PaperAnalysis(paper_id=paper.id, kind="summary", content=result["answer"]))
    db.commit()
    return {**result, "paper_ids": payload.paper_ids}

@router.post("/methodology")
def methodology(payload: AnalysisRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    papers = selected(payload.paper_ids, db, user)
    result = run("extract methodology algorithms dataset metrics limitations", context_for(papers, db))
    for paper in papers: db.add(PaperAnalysis(paper_id=paper.id, kind="methodology", content=result["answer"]))
    db.commit()
    return {**result, "paper_ids": payload.paper_ids}

@router.post("/limitations")
def limitations(payload: AnalysisRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    papers = selected(payload.paper_ids, db, user)
    result = run("extract methodology and limitations", context_for(papers, db))
    for paper in papers: db.add(PaperAnalysis(paper_id=paper.id, kind="limitations", content=result["answer"]))
    db.commit()
    return {**result, "paper_ids": payload.paper_ids}

@router.get("/export")
def export(paper_id: int, kind: str = "summary", db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter_by(id=paper_id, owner_id=user.id).first()
    if not paper: raise HTTPException(404, "Paper not found.")
    analysis = db.query(PaperAnalysis).filter_by(paper_id=paper_id, kind=kind).order_by(PaperAnalysis.created_at.desc()).first()
    if not analysis: raise HTTPException(404, "Generate this analysis before exporting it.")
    return Response(pdf_bytes(f"{paper.title} — {kind}", analysis.content), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{kind}-{paper_id}.pdf"'})
