"""Document conversion and report generation service."""
import logging
from pathlib import Path
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from docx import Document as WordDocument
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

from app.core.config import get_settings
from app.models.models import Document, ReviewResult

settings = get_settings()
logger = logging.getLogger(__name__)


class ConversionService:
    """Service for generating review reports and converted documents."""
    
    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_review_report(self, document: Document, reviews: list[ReviewResult]) -> str:
        """
        Generate a Word document report containing review results.
        Returns the path to the generated file.
        """
        try:
            doc = WordDocument()
            
            # Title
            title = doc.add_heading('문서 검토 결과 보고서', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Metadata
            doc.add_paragraph(f"문서명: {document.original_filename}")
            doc.add_paragraph(f"검토 일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            doc.add_paragraph(f"총 위반 사항: {len(reviews)}건")
            
            doc.add_heading('검토 요약', level=1)
            
            # Statistics
            # pending_count, etc. calculation could be here
            
            doc.add_heading('상세 위반 사항', level=1)
            
            if not reviews:
                doc.add_paragraph("발견된 위반 사항이 없습니다.")
            
            for i, review in enumerate(reviews, 1):
                p = doc.add_heading(f"{i}. {review.violation_type.name}", level=2)
                
                # Table for details
                table = doc.add_table(rows=4, cols=2)
                table.style = 'Table Grid'
                table.autofit = False
                table.allow_autofit = False
                
                # Set column widths
                for row in table.rows:
                    row.cells[0].width = Inches(1.5)
                    row.cells[1].width = Inches(4.5)

                self._set_row(table.rows[0], "위치", f"{review.location.get('page', '-')}페이지, {review.location.get('line_num', '-')}줄")
                self._set_row(table.rows[1], "위반 내용", review.violated_text)
                self._set_row(table.rows[2], "수정 제안", review.suggested_fix or "-")
                self._set_row(table.rows[3], "결정 상태", review.user_decision.value)
                
                doc.add_paragraph("")  # Spacer

            # Save file
            filename = f"report_{document.id}.docx"
            output_path = settings.converted_path / filename
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # In async context, wrapping blocking IO might be needed, but for now we do direct save
            # Using run_in_executor is recommended for file/CPU bound tasks
            import asyncio
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, doc.save, str(output_path))
            
            logger.info(f"Generated report at {output_path}")
            
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Report generation failed: {str(e)}")
            raise

    def _set_row(self, row, label, value):
        row.cells[0].text = label
        row.cells[0].paragraphs[0].runs[0].bold = True
        row.cells[1].text = str(value)

    async def convert_markdown_to_docx(self, markdown_path: str, output_path: str):
        """
        Convert processed markdown back to docx (Placeholder).
        Real implementation requires pandoc or complex markdown parsing.
        Here we might just dump text or use simplified logic.
        """
        pass
