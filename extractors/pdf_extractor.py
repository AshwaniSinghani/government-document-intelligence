from pathlib import Path
from typing import Any, BinaryIO, Dict, Union
from pypdf import PdfReader


class PDFExtractor:
    """Extracts text and metadata from government PDF documents using pypdf."""

    def extract(
        self,
        pdf_source: Union[str, Path, BinaryIO],
        filename: str = "uploaded_document.pdf",
        category: str = "Government Circular / PDF",
    ) -> Dict[str, Any]:
        reader = PdfReader(pdf_source)
        metadata = reader.metadata or {}

        pages_text = []
        for idx, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages_text.append(f"--- Page {idx} ---\n{text.strip()}")

        full_text = "\n\n".join(pages_text)

        # Use PDF metadata title if available; otherwise clean up the filename
        raw_title = metadata.get("/Title") or Path(filename).stem.replace("_", " ").title()
        author = metadata.get("/Author") or "Government Department (PDF Upload)"

        # Create a short preview summary from the first 300 characters
        preview = full_text[:300].replace("\n", " ").strip()
        summary = f"{preview}..." if len(full_text) > 300 else preview

        return {
            "title": str(raw_title).strip(),
            "issuing_organization": str(author).strip(),
            "category": category,
            "publication_date": None,  # Can be set manually in Streamlit UI if needed
            "summary": summary or f"Extracted PDF ({len(reader.pages)} pages)",
            "full_text": full_text,
            "page_count": len(reader.pages),
        }
