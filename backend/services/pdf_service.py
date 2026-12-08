"""PDF extraction that keeps page numbers and reports scanned documents honestly."""
from pypdf import PdfReader

def read_pdf(path: str):
    reader = PdfReader(path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append({"page": number, "text": text})
    if not pages:
        raise ValueError("No selectable text was found. This PDF may be scanned; OCR is not enabled.")
    return pages

def chunks_from_pages(pages, size=1000, overlap=150):
    chunks = []
    for item in pages:
        text = item["text"]
        start = 0
        while start < len(text):
            end = min(start + size, len(text))
            chunk = text[start:end].strip()
            if chunk:
                chunks.append({"page": item["page"], "text": chunk})
            if end >= len(text):
                break
            start = max(start + 1, end - overlap)
    return chunks
