"""
Document & File Parser

Handles PDF, DOCX, SQL, plain text, logs, and other formats.
"""

import base64
import logging
from pathlib import Path
from typing import Optional

from ..core.exceptions import FileParseError

logger = logging.getLogger(__name__)


class DocumentParser:
    """Parses various document formats to plain text."""

    SUPPORTED_EXTENSIONS = {
        "txt", "log", "csv", "json", "xml", "sql",
        "pdf", "docx", "doc", "pptx", "xlsx",
        "py", "js", "java", "cpp", "c", "go",
    }

    @staticmethod
    def parse(content: str, filename: Optional[str] = None, input_type: str = "text") -> tuple[str, str]:
        """
        Parse content and return (text, detected_type).
        
        Args:
            content: Raw content (base64 for files)
            filename: Original filename (optional)
            input_type: text | file | sql | chat | log
            
        Returns:
            (parsed_text, content_type)
        """
        try:
            # Detect type from filename if available
            if filename:
                ext = filename.split(".")[-1].lower()
                if ext == "pdf":
                    return DocumentParser._parse_pdf(content), "pdf"
                elif ext in ("docx", "doc"):
                    return DocumentParser._parse_docx(content), "docx"
                elif ext == "sql":
                    return DocumentParser._parse_sql(content), "sql"

            # Handle base64-encoded files
            if input_type == "file":
                try:
                    decoded = base64.b64decode(content).decode("utf-8", errors="ignore")
                    return decoded, "file"
                except Exception as e:
                    logger.warning(f"Base64 decode failed: {e}, treating as text")

            # Default: treat as text
            return content, "text"

        except Exception as e:
            raise FileParseError(filename or "unknown", str(e))

    @staticmethod
    def _parse_pdf(content: str) -> str:
        """Extract text from PDF (base64)."""
        try:
            import PyPDF2
            from io import BytesIO

            pdf_data = base64.b64decode(content)
            pdf_file = BytesIO(pdf_data)
            reader = PyPDF2.PdfReader(pdf_file)

            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"

            return text

        except ImportError:
            logger.warning("PyPDF2 not installed, returning base text")
            return content
        except Exception as e:
            raise FileParseError("document.pdf", f"PDF parsing failed: {e}")

    @staticmethod
    def _parse_docx(content: str) -> str:
        """Extract text from DOCX (base64)."""
        try:
            from docx import Document
            from io import BytesIO

            docx_data = base64.b64decode(content)
            doc = Document(BytesIO(docx_data))

            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"

            return text

        except ImportError:
            logger.warning("python-docx not installed")
            return content
        except Exception as e:
            raise FileParseError("document.docx", f"DOCX parsing failed: {e}")

    @staticmethod
    def _parse_sql(content: str) -> str:
        """Clean SQL content."""
        # Just remove excess whitespace
        return "\n".join(line.strip() for line in content.split("\n") if line.strip())

    @staticmethod
    def detect_input_type(content: str, filename: Optional[str] = None) -> str:
        """Detect content type from content or filename."""
        if filename:
            ext = filename.split(".")[-1].lower()
            if ext == "sql":
                return "sql"
            elif ext == "log":
                return "log"
            elif ext in ("pdf", "docx", "doc"):
                return "file"

        # Heuristics
        if content.startswith("SELECT") or content.startswith("INSERT"):
            return "sql"
        elif "ERROR" in content or "WARN" in content:
            return "log"
        else:
            return "text"
