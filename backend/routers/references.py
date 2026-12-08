from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from database.db_manager import get_db
from models import Paper, Reference
from agents.tools.reference_tool import run
from services.export_service import pdf_bytes
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/api/references", tags=["References"])

@router.get("")
def list_references(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.query(Reference).join(Paper, Reference.paper_id == Paper.id).filter(Paper.owner_id == user.id).order_by(Reference.id.desc()).all()
    return [{"id": r.id, "paper_id": r.paper_id, "title": r.title, "authors": r.authors, "publication_year": r.publication_year, "doi": r.doi, "source": r.source} for r in rows]

@router.post("/extract")
def extract(paper_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter_by(id=paper_id, owner_id=user.id).first()
    if not paper: raise HTTPException(404, "Paper not found.")
    entries = run("\n".join(chunk.content for chunk in paper.chunks))
    if not entries:
        return {"references": [], "count": 0, "note": "No recognizable reference section was found. No entries were fabricated."}
    for entry in entries:
        raw = entry["raw"]
        db.add(Reference(paper_id=paper_id, title=raw, authors="Not found", publication_year=entry["year"], doi=entry["doi"]))
    db.commit()
    return {"references": entries, "count": len(entries), "note": "Extracted bibliography lines may require manual verification."}

@router.get("/export")
def export(style: str = "IEEE", db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if style.upper() not in {"IEEE", "APA"}: raise HTTPException(400, "Style must be IEEE or APA.")
    rows = db.query(Reference).join(Paper, Reference.paper_id == Paper.id).filter(Paper.owner_id == user.id).all()
    lines = []
    for i, r in enumerate(rows, 1):
        if style.upper() == "IEEE": lines.append(f"[{i}] {r.title}. {r.publication_year}. DOI: {r.doi}.")
        else: lines.append(f"{r.title} ({r.publication_year}). DOI: {r.doi}.")
    return Response("\n".join(lines), media_type="text/plain", headers={"Content-Disposition": f"attachment; filename=references-{style.lower()}.txt"})
