import re
from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database.db_manager import get_db
from models import Paper, PaperAnalysis, ResearchGap, Reference
from models import User
from routers.auth import get_current_user
from pypdf import PdfReader

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

YEAR_PATTERN = re.compile(r"(?<!\d)(?:19\d{2}|20\d{2})(?!\d)")
PUBLICATION_CUE = re.compile(r"published(?:\s+online)?|publication\s+date|copyright|©|\bjournal\b|proceedings", re.IGNORECASE)

def publication_year_from_pdf(path):
    reader = PdfReader(path)
    for page in reader.pages[:2]:
        page_text = page.extract_text() or ""
        for line in page_text.splitlines():
            cue = PUBLICATION_CUE.search(line)
            if not cue:
                continue
            years = [int(match.group()) for match in YEAR_PATTERN.finditer(line)]
            years = [year for year in years if 1900 <= year <= date.today().year]
            if years:
                return str(max(years))
    return None

@router.post("/extract-years")
def extract_publication_years(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    papers = db.query(Paper).filter_by(owner_id=user.id).all()
    updated, unmatched = [], []
    for paper in papers:
        if paper.publication_year and paper.publication_year != "Not found":
            continue
        try:
            year = publication_year_from_pdf(paper.stored_path)
        except Exception:
            year = None
        if year:
            paper.publication_year = year
            updated.append({"id": paper.id, "title": paper.title, "year": year})
        else:
            unmatched.append(paper.title)
    db.commit()
    return {"updated": updated, "unmatched": unmatched, "updated_count": len(updated)}

@router.get("")
def analytics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    papers = db.query(Paper).filter_by(owner_id=user.id).all()
    paper_ids = [paper.id for paper in papers]
    years = {}
    topics = {}
    for paper in papers:
        year = paper.publication_year
        if year != "Not found": years[year] = years.get(year, 0) + 1
        topics[paper.topic] = topics.get(paper.topic, 0) + 1
    analyzed = db.query(func.count(func.distinct(PaperAnalysis.paper_id))).filter(PaperAnalysis.paper_id.in_(paper_ids)).scalar() if paper_ids else 0
    return {"total_papers": len(papers), "papers_analyzed": analyzed,
            "total_chunks": sum(len(p.chunks) for p in papers), "candidate_gap_analyses": db.query(ResearchGap).filter_by(owner_id=user.id).count(),
            "reference_count": db.query(Reference).join(Paper, Reference.paper_id == Paper.id).filter(Paper.owner_id == user.id).count(), "publication_years": [{"year": y, "count": c} for y, c in sorted(years.items())],
            "topics": [{"topic": k, "count": v} for k, v in topics.items()], "algorithms": [], "methodologies": [],
            "notice": "Charts only show extracted metadata. Algorithm and methodology charts appear after structured extractions are saved."}
