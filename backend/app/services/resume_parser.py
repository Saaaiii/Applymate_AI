from pathlib import Path

import fitz
from docx import Document


def extract_pdf_text(file_path: str) -> str:
    """Extract selectable text from a PDF file."""

    text_parts = []

    with fitz.open(file_path) as pdf:
        if pdf.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        for page in pdf:
            page_text = page.get_text("text")

            if page_text.strip():
                text_parts.append(page_text)

    return "\n".join(text_parts).strip()


def extract_docx_text(file_path: str) -> str:
    """Extract text from DOCX paragraphs and tables."""

    document = Document(file_path)
    text_parts = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text_parts.append(paragraph.text.strip())

    for table in document.tables:
        for row in table.rows:
            row_text = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if row_text:
                text_parts.append(" | ".join(row_text))

    return "\n".join(text_parts).strip()


def extract_resume_text(file_path: str, file_type: str) -> str:
    """Select the appropriate parser based on file type."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError("Stored resume file was not found.")

    if file_type.lower() == "pdf":
        return extract_pdf_text(str(path))

    if file_type.lower() == "docx":
        return extract_docx_text(str(path))

    raise ValueError("Unsupported resume file format.")