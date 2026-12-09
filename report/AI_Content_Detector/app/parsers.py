"""Document text extraction for TXT, DOCX, and PDF uploads."""

import io
from pathlib import Path
from typing import Union

import docx
from pypdf import PdfReader


def extract_text_from_bytes(file_bytes: bytes, filename: str) -> str:
    """Extract UTF-8 text from .txt, .docx, or .pdf files."""
    ext = Path(filename).suffix.lower()

    if ext == ".txt":
        for enc in ("utf-8", "utf-16", "latin-1"):
            try:
                return file_bytes.decode(enc).strip()
            except UnicodeDecodeError:
                continue
        return file_bytes.decode("utf-8", errors="replace").strip()

    if ext == ".docx":
        document = docx.Document(io.BytesIO(file_bytes))
        paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(file_bytes))
        pages = []
        for page in reader.pages:
            txt = page.extract_text() or ""
            if txt.strip():
                pages.append(txt.strip())
        return "\n".join(pages)

    raise ValueError(f"Unsupported file format: {ext}. Please upload .txt, .docx, or .pdf.")


def extract_text_from_path(path: Union[str, Path]) -> str:
    p = Path(path)
    return extract_text_from_bytes(p.read_bytes(), p.name)
