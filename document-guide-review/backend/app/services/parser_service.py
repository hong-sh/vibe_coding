"""Document parsing service using python-docx and pypdf."""
import logging
from pathlib import Path

from app.models.models import Document

logger = logging.getLogger(__name__)


class ParserService:
    """Service for parsing PDF and Word documents to Markdown."""

    async def parse(self, file_path: str) -> str:
        """Parse document to markdown string."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = path.suffix.lower()
        
        try:
            if ext == ".pdf":
                return self._parse_pdf(path)
            elif ext in [".docx", ".doc"]:
                return self._parse_docx(path)
            elif ext in [".txt", ".md"]:
                return path.read_text(encoding="utf-8")
            else:
                raise ValueError(f"Unsupported file format: {ext}")
        except Exception as e:
            logger.error(f"Parsing failed for {file_path}: {str(e)}")
            # Fallback to dummy if parsing fails completely
            return f"# Parsing Error\n\nFailed to parse {path.name}.\nError: {str(e)}"

    def _parse_pdf(self, path: Path) -> str:
        """Parse PDF file."""
        import pypdf
        
        text_content = []
        try:
            reader = pypdf.PdfReader(str(path))
            text_content.append(f"# {path.name}\n")
            
            for i, page in enumerate(reader.pages):
                text_content.append(f"\n## Page {i+1}\n")
                text_content.append(page.extract_text())
                
            return "\n".join(text_content)
        except Exception as e:
            logger.error(f"PDF parsing error: {e}")
            raise

    def _parse_docx(self, path: Path) -> str:
        """Parse Word file."""
        import docx
        
        text_content = []
        try:
            doc = docx.Document(str(path))
            text_content.append(f"# {path.name}\n")
            
            for para in doc.paragraphs:
                # Simple conversion: headings to markdown headings
                if para.style.name.startswith('Heading'):
                    level = 1
                    try:
                        level = int(para.style.name.split(' ')[-1])
                    except:
                        pass
                    text_content.append(f"\n{'#' * level} {para.text}\n")
                else:
                    text_content.append(para.text + "\n")
                    
            return "\n".join(text_content)
        except Exception as e:
            logger.error(f"Docx parsing error: {e}")
            raise
