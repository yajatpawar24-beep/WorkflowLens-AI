"""
Ingestion Agent - Document Processing
Extracts text from PDF, DOCX, and TXT files.
"""

from typing import Dict, Any
from pathlib import Path
from docx import Document
from pypdf import PdfReader
import io


class IngestionAgent:
    """
    Processes documents and extracts raw text.
    Supports: PDF, DOCX, TXT
    """

    def __init__(self):
        self.supported_formats = ['pdf', 'docx', 'txt']

    def process_document(self, file_path: str = None, file_bytes: bytes = None, filename: str = None) -> Dict[str, Any]:
        """
        Extract text from document.

        Args:
            file_path: Path to document file
            file_bytes: Document bytes (for uploaded files)
            filename: Original filename

        Returns:
            Dictionary with extracted text and metadata
        """
        if file_path:
            path = Path(file_path)
            filename = path.name
            extension = path.suffix.lower()[1:]
        elif filename:
            extension = filename.split('.')[-1].lower()
        else:
            raise ValueError("Either file_path or filename must be provided")

        # Validate format
        if extension not in self.supported_formats:
            raise ValueError(f"Unsupported format: {extension}. Supported: {self.supported_formats}")

        # Extract text based on format
        if extension == 'txt':
            text = self._extract_txt(file_path, file_bytes)
        elif extension == 'docx':
            text = self._extract_docx(file_path, file_bytes)
        elif extension == 'pdf':
            text = self._extract_pdf(file_path, file_bytes)
        else:
            raise ValueError(f"Handler not implemented for: {extension}")

        return {
            "filename": filename,
            "format": extension,
            "text": text,
            "char_count": len(text),
            "word_count": len(text.split()),
            "success": True
        }

    def _extract_txt(self, file_path: str = None, file_bytes: bytes = None) -> str:
        """Extract text from TXT file"""
        if file_bytes:
            return file_bytes.decode('utf-8')
        else:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()

    def _extract_docx(self, file_path: str = None, file_bytes: bytes = None) -> str:
        """Extract text from DOCX file"""
        if file_bytes:
            doc = Document(io.BytesIO(file_bytes))
        else:
            doc = Document(file_path)

        # Extract all paragraphs
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

        # Extract tables
        tables_text = []
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text for cell in row.cells]
                tables_text.append(" | ".join(row_text))

        all_text = "\n".join(paragraphs)
        if tables_text:
            all_text += "\n\nTABLES:\n" + "\n".join(tables_text)

        return all_text

    def _extract_pdf(self, file_path: str = None, file_bytes: bytes = None) -> str:
        """Extract text from PDF file using pypdf"""
        try:
            if file_bytes:
                pdf_file = io.BytesIO(file_bytes)
            else:
                pdf_file = open(file_path, 'rb')

            reader = PdfReader(pdf_file)

            # Extract text from all pages
            text_parts = []
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text()
                if page_text.strip():
                    text_parts.append(f"--- Page {page_num} ---\n{page_text}")

            if not file_bytes:
                pdf_file.close()

            if not text_parts:
                return "PDF appears to be empty or contains no extractable text."

            return "\n\n".join(text_parts)

        except Exception as e:
            return f"Error extracting PDF: {str(e)}"
