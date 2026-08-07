"""
Simple PDF text extraction. No OCR/production parsing required per the
assignment brief - plain text extraction via pdfplumber is sufficient.
"""
import pdfplumber


def extract_text_from_pdf(file_path: str) -> str:
    """Extract all text content from a PDF file, page by page."""
    text_parts = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts).strip()
