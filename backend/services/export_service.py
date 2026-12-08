"""Small text export helper; frontend can download generated text directly."""
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def pdf_bytes(title: str, content: str):
    buffer = BytesIO()
    page = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 55
    page.setFont("Helvetica-Bold", 15)
    page.drawString(48, y, title[:90])
    y -= 28
    page.setFont("Helvetica", 10)
    for paragraph in content.splitlines():
        if y < 55:
            page.showPage(); page.setFont("Helvetica", 10); y = height - 55
        words = paragraph.split()
        line = ""
        for word in words:
            if len(line) + len(word) > 105:
                page.drawString(48, y, line); y -= 14; line = word
            else:
                line = f"{line} {word}".strip()
        if line:
            page.drawString(48, y, line); y -= 14
    page.save()
    return buffer.getvalue()
