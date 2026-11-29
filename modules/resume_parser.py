import io
from pathlib import Path


def extract_resume_text(file_bytes: bytes, filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return _extract_pdf(file_bytes)
    if ext == ".docx":
        return _extract_docx(file_bytes)
    if ext == ".txt":
        return file_bytes.decode("utf-8", errors="ignore")
    raise ValueError("Unsupported file format. Please upload a PDF, DOCX or TXT file.")


def _pdf_with_pymupdf(b):
    import fitz  # PyMuPDF
    doc = fitz.open(stream=b, filetype="pdf")
    return "\n".join(page.get_text("text") for page in doc)


def _pdf_with_pdfplumber(b):
    import pdfplumber
    with pdfplumber.open(io.BytesIO(b)) as pdf:
        return "\n".join((p.extract_text() or "") for p in pdf.pages)


def _pdf_with_pypdf(b):
    from pypdf import PdfReader
    return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(b)).pages)


def _extract_pdf(file_bytes):
    """Try several PDF engines so one missing/odd library never breaks the app."""
    best = ""
    for engine in (_pdf_with_pymupdf, _pdf_with_pdfplumber, _pdf_with_pypdf):
        try:
            text = (engine(file_bytes) or "").strip()
        except Exception:
            continue
        if len(text) > len(best):
            best = text
        if len(best) >= 80:
            return best
    if len(best) < 30:  # probably a scanned PDF -> optional OCR
        try:
            import pytesseract
            from pdf2image import convert_from_bytes
            images = convert_from_bytes(file_bytes, dpi=200)
            ocr = "\n".join(pytesseract.image_to_string(img) for img in images).strip()
            if len(ocr) > len(best):
                best = ocr
        except Exception:
            pass
    return best


def _extract_docx(file_bytes):
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            cells = []
            for cell in row.cells:
                if cell.text not in cells:  # merged cells repeat
                    cells.append(cell.text)
            parts.append(" | ".join(cells))
    return "\n".join(parts)
