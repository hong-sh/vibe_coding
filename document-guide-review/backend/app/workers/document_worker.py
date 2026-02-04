import logging
import json
from sqlalchemy import select
from app.core.config import get_settings
from app.models.models import Document, DocumentStatus
from app.services.parser_service import ParserService
from app.services.review_service import ReviewService
from app.services.ai.ner_module import NERService
from app.services.ai.embedding_module import EmbeddingService
from app.services.ai.llm_module import LLMService

logger = logging.getLogger(__name__)
settings = get_settings()

class DocumentWorker:
    """Worker for processing uploaded documents."""

    def __init__(self, db_session_factory):
        self.db_session_factory = db_session_factory
        self.parser_service = ParserService()
        # Initialize AI services locally for the worker
        # In production, these might be injected or singletons
        self.ner_service = NERService()
        self.embedding_service = EmbeddingService()
        self.llm_service = LLMService()

    async def handle_message(self, message: dict):
        """RabbitMQ message handler wrapper."""
        document_id = message.get("document_id")
        if not document_id:
            logger.error("Message missing document_id")
            return
        
        await self.process_document(document_id)

    async def process_document(self, document_id: str):
        """Process a single document."""
        logger.info(f"Processing document {document_id}")
        
        async with self.db_session_factory() as db:
            try:
                # 1. 문서 상태 업데이트: PARSING
                stmt = select(Document).where(Document.id == document_id)
                result = await db.execute(stmt)
                document = result.scalar_one_or_none()
                
                if not document:
                    logger.error(f"Document {document_id} not found")
                    return
                
                document.status = DocumentStatus.PARSING
                await db.commit()
                
                # 2. 파싱
                if not document.storage_path:
                    raise ValueError("Document storage path is missing")
                
                # ParserService를 통해 파싱
                markdown_content = await self.parser_service.parse(document.storage_path)
                
                # 마크다운 저장
                markdown_filename = f"{document_id}.md"
                markdown_path = settings.markdown_path / markdown_filename
                markdown_path.parent.mkdir(parents=True, exist_ok=True)
                
                # 텍스트 파일 저장
                with open(markdown_path, "w", encoding="utf-8") as f:
                    f.write(markdown_content)
                    
                document.markdown_path = str(markdown_path)
                document.status = DocumentStatus.REVIEWING
                await db.commit()
                
                # 3. 검토 (ReviewService)
                review_service = ReviewService(
                    db=db,
                    ner_service=self.ner_service,
                    embedding_service=self.embedding_service,
                    llm_service=self.llm_service
                )
                
                await review_service.review_document(document_id, markdown_content)
                
                # 4. 상태 업데이트: COMPLETED
                # review_document가 실패하지 않고 반환되면 완료된 것으로 간주
                # (상태 업데이트는 review_service 내부가 아닌 여기서 수행해도 됨, 
                # 하지만 ReviewService 내에서 진행 상황별 업데이트가 더 좋을 수 있음)
                # 여기서는 확실히 한번 더 체크
                stmt = select(Document).where(Document.id == document_id)
                result = await db.execute(stmt)
                doc = result.scalar_one()
                # ReviewService가 이미 상태를 바꿨을 수도 있지만 COMPLETED 확인
                doc.status = DocumentStatus.COMPLETED
                await db.commit()
                
                logger.info(f"Document {document_id} processing completed")
                
                # 5. Webhook 알림 (Optional)
                webhook_url = settings.webhook_url if hasattr(settings, 'webhook_url') else None
                if webhook_url:
                    # 실제 구현 시: await httpx.post(webhook_url, json={"document_id": document_id, "status": "COMPLETED"})
                    logger.info(f"Sending webhook to {webhook_url} for document {document_id}")
                else:
                    logger.info(f"No webhook URL configured. Skipping notification for {document_id}")

            except Exception as e:
                logger.error(f"Error processing document {document_id}: {str(e)}")
                # 상태 업데이트: FAILED
                try:
                    stmt = select(Document).where(Document.id == document_id)
                    result = await db.execute(stmt)
                    doc = result.scalar_one_or_none()
                    if doc:
                        doc.status = DocumentStatus.FAILED
                        # doc.error_message = str(e) # 모델에 필드 추가 필요할 수 있음
                        await db.commit()
                except Exception as db_e:
                    logger.error(f"Failed to update document status to FAILED: {str(db_e)}")
