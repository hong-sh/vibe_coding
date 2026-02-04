import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.models.models import Document, DocumentStatus
from app.workers.document_worker import DocumentWorker

@pytest.mark.asyncio
async def test_worker_process_document(db_session):
    # Setup: Create a document
    doc = Document(
        id="test-doc-id",
        user_id="test-user",
        original_filename="test.pdf",
        storage_path="/tmp/test.pdf",
        status=DocumentStatus.UPLOADING
    )
    db_session.add(doc)
    await db_session.commit()
    
    # Mock services
    with patch("app.workers.document_worker.ParserService") as MockParser, \
         patch("app.workers.document_worker.ReviewService") as MockReview:
        
        # Setup Mocks
        parser_instance = MockParser.return_value
        parser_instance.parse = AsyncMock(return_value="# Test Content")
        
        review_instance = MockReview.return_value
        review_instance.review_document = AsyncMock(return_value=None)
        
        # Setup Worker
        # We need a session factory that returns the test session
        async def mock_session_factory():
            yield db_session
            
        worker = DocumentWorker(lambda: mock_session_factory())
        # Replace the services created in __init__ with our mocks if needed
        # Since we patched the classes, __init__ should have used the mocks.
        # But wait, __init__ imports them. Patching where they are used is key.
        # The imports in document_worker.py are:
        # from app.services.parser_service import ParserService
        # from app.services.review_service import ReviewService
        
        # Override instance attributes just in case
        worker.parser_service = parser_instance
        
        # Action
        await worker.process_document("test-doc-id")
        
        # Verify
        await db_session.refresh(doc)
        assert doc.status == DocumentStatus.COMPLETED
        assert doc.markdown_path is not None
        
        parser_instance.parse.assert_called_once()
        # ReviewService instance is created inside process_document, so we check the mock class interaction
        MockReview.assert_called_once()
        review_instance.review_document.assert_called_once()

@pytest.mark.asyncio
async def test_worker_process_document_fail(db_session):
    # Setup: Create a document
    doc = Document(
        id="fail-doc-id",
        user_id="test-user",
        original_filename="fail.pdf",
        storage_path="/tmp/fail.pdf",
        status=DocumentStatus.UPLOADING
    )
    db_session.add(doc)
    await db_session.commit()
    
    # Mock services to raise error
    with patch("app.workers.document_worker.ParserService") as MockParser:
        parser_instance = MockParser.return_value
        parser_instance.parse = AsyncMock(side_effect=Exception("Parsing failed"))
        
        async def mock_session_factory():
            yield db_session
            
        worker = DocumentWorker(lambda: mock_session_factory())
        worker.parser_service = parser_instance
        
        # Action
        await worker.process_document("fail-doc-id")
        
        # Verify status is FAILED
        await db_session.refresh(doc)
        assert doc.status == DocumentStatus.FAILED
