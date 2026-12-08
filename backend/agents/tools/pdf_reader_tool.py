from services.pdf_service import read_pdf, chunks_from_pages

def run(path: str):
    pages = read_pdf(path)
    return {"pages": pages, "chunks": chunks_from_pages(pages)}
