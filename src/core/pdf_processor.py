"""
PDF processor for Chidinma AI Assistant.
Extracts text from uploaded PDF files.
"""

from typing import Tuple

import PyPDF2


class PDFProcessor:
    """Reads and extracts text from PDF files."""

    MAX_PAGES = 100
    MAX_CONTENT_LENGTH = 60_000  # characters

    def extract_text(self, pdf_file) -> Tuple[bool, str]:
        """
        Extract text from an uploaded PDF file-like object.
        Returns (success, text_or_error_message).
        """
        try:
            reader = PyPDF2.PdfReader(pdf_file)
        except PyPDF2.errors.PdfReadError:
            return False, (
                "This file appears to be a corrupted or password-protected PDF. "
                "Please try a different file."
            )
        except Exception:
            return False, (
                "I couldn't open this file. Make sure it's a valid PDF and try again."
            )

        num_pages = len(reader.pages)
        if num_pages == 0:
            return False, "This PDF appears to be empty. Please upload a PDF with content."

        pages_to_read = min(num_pages, self.MAX_PAGES)
        text_parts = []

        for i in range(pages_to_read):
            try:
                page_text = reader.pages[i].extract_text() or ""
                text_parts.append(page_text)
            except Exception:
                # Skip unreadable pages gracefully
                continue

        full_text = "\n".join(text_parts).strip()

        if not full_text or len(full_text) < 50:
            return False, (
                "I couldn't extract readable text from this PDF. "
                "It may be a scanned image PDF without OCR. "
                "Try a PDF with selectable text."
            )

        truncated = full_text[: self.MAX_CONTENT_LENGTH]
        note = ""
        if num_pages > self.MAX_PAGES:
            note = f"\n\n_(Note: Only the first {self.MAX_PAGES} of {num_pages} pages were processed.)_"

        return True, truncated + note

    def get_page_count(self, pdf_file) -> int:
        """Return the number of pages in a PDF, or 0 on error."""
        try:
            reader = PyPDF2.PdfReader(pdf_file)
            return len(reader.pages)
        except Exception:
            return 0
