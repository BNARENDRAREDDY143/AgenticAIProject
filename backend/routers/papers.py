import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database.db_manager import get_db
from models import Paper, PaperChunk
from services.pdf_service import read_pdf, chunks_from_pages
from services.rag_service import index_paper, delete_paper
from config import UPLOAD_DIR, MAX_UPLOAD_BYTES, CHUNK_SIZE, CHUNK_OVERLAP
from routers.auth import get_current_user
from models import User

router = APIRouter(prefix="/api/papers", tags=["Research papers"])

def serialize(paper):
    return {"id": paper.id, "title": paper.title, "filename": paper.filename, "authors": paper.authors,
            "publication_year": paper.publication_year, "abstract": paper.abstract, "doi": paper.doi,
            "topic": paper.topic, "processing_status": paper.processing_status,
            "upload_date": paper.created_at.isoformat(), "chunks": len(paper.chunks)}

@router.post("/upload")
async def upload(files: list[UploadFile] = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not files: raise HTTPException(400, "Select at least one PDF.")
    results, errors = [], []
    for file in files:
        if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
            errors.append({"filename": file.filename, "error": "Only PDF files are supported."}); continue
        content = await file.read(MAX_UPLOAD_BYTES + 1)
        if len(content) > MAX_UPLOAD_BYTES:
            errors.append({"filename": file.filename, "error": "File exceeds the upload size limit."}); continue
        path = UPLOAD_DIR / f"{uuid.uuid4().hex}.pdf"
        try:
            path.write_bytes(content)
            pages = read_pdf(str(path))
            chunks = chunks_from_pages(pages, CHUNK_SIZE, CHUNK_OVERLAP)
            title = Path(file.filename).stem.replace("_", " ")
            paper = Paper(owner_id=user.id, title=title, filename=Path(file.filename).name, stored_path=str(path),
                          authors="Not found", publication_year="Not found", abstract="Not found", doi="Not found")
            db.add(paper); db.flush()
            for item in chunks: db.add(PaperChunk(paper_id=paper.id, page_number=item["page"], content=item["text"]))
            try:
                index_paper(paper.id, paper.title, chunks)
            except Exception:
                paper.processing_status = "needs_indexing"
            db.commit(); db.refresh(paper); results.append(serialize(paper))
        except Exception as exc:
            db.rollback(); path.unlink(missing_ok=True)
            if isinstance(exc, PermissionError):
                errors.append({"filename": file.filename, "error": f"Cannot write uploaded PDFs to {UPLOAD_DIR}. Grant the app permission to write to this folder and retry."})
            else:
                errors.append({"filename": file.filename, "error": str(exc)})
    return {"papers": results, "errors": errors}

@router.get("")
def list_papers(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return [serialize(p) for p in db.query(Paper).filter_by(owner_id=user.id).order_by(Paper.created_at.desc()).all()]

@router.get("/{paper_id}")
def get_paper(paper_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter_by(id=paper_id, owner_id=user.id).first()
    if not paper: raise HTTPException(404, "Paper not found.")
    data = serialize(paper)
    data["pages"] = sorted({chunk.page_number for chunk in paper.chunks if chunk.page_number})
    return data

@router.get("/{paper_id}/file")
def get_paper_file(paper_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter_by(id=paper_id, owner_id=user.id).first()
    if not paper: raise HTTPException(404, "Paper not found.")
    path = Path(paper.stored_path)
    if not path.is_file(): raise HTTPException(404, "The PDF file is no longer available. Upload it again.")
    return FileResponse(path, media_type="application/pdf", filename=paper.filename, content_disposition_type="inline")

@router.post("/{paper_id}/reindex")
def reindex_paper(paper_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter_by(id=paper_id, owner_id=user.id).first()
    if not paper: raise HTTPException(404, "Paper not found.")
    pages = read_pdf(paper.stored_path)
    chunks = chunks_from_pages(pages, CHUNK_SIZE, CHUNK_OVERLAP)
    try:
        index_paper(paper.id, paper.title, chunks)
    except Exception as exc:
        raise HTTPException(503, "Could not re-index this paper. Confirm Ollama and Nomic Embed Text are running.") from exc
    db.query(PaperChunk).filter_by(paper_id=paper.id).delete()
    for item in chunks: db.add(PaperChunk(paper_id=paper.id, page_number=item["page"], content=item["text"]))
    paper.processing_status = "indexed"
    db.commit()
    return serialize(paper)

@router.delete("/{paper_id}")
def remove_paper(paper_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter_by(id=paper_id, owner_id=user.id).first()
    if not paper: raise HTTPException(404, "Paper not found.")
    delete_paper(paper_id); Path(paper.stored_path).unlink(missing_ok=True)
    db.delete(paper); db.commit()
    return {"deleted": paper_id}
