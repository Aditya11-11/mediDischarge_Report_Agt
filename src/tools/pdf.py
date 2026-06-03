"""
src.tools.pdf — PDF ingestion and clinical text extraction utilities.
Optimized for medical records including OCR-based text layers and tables.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional
import pdfplumber

class PDFExtractor:
    """Handles text and table extraction from clinical PDF documents."""

    @staticmethod
    def get_full_text(pdf_path: str | Path) -> str:
        """Extract and clean all text from the PDF document."""
        text_parts = []
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text() or "[UNREADABLE PAGE]"
                text_parts.append(f"--- [Page {i+1}] ---\n{page_text}")
        return "\n\n".join(text_parts)

    @staticmethod
    def get_tables(pdf_path: str | Path) -> List[List[List[Optional[str]]]]:
        """Extract all structured tables from the document."""
        tables = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_tables()
                if extracted:
                    tables.extend(extracted)
        return tables
