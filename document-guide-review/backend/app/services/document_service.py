"""Document processing service."""
import shutil
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.models import Document, DocumentStatus

settings = get_settings()


class DocumentService:
    """Service for document operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def upload_document(
        self,
        user_id: str,
        filename: str,
        file_content: bytes,
    ) -> Document:
        """Upload and save a document."""
        # Validate file extension
        ext = Path(filename).suffix.lower()
        if ext not in settings.allowed_extensions:
            raise ValueError(f"Unsupported file format: {ext}. Allowed: {settings.allowed_extensions}")
        
        # Validate file size
        file_size = len(file_content)
        max_size = settings.max_upload_size_mb * 1024 * 1024
        if file_size > max_size:
            raise ValueError(f"File too large: {file_size} bytes. Max: {max_size} bytes")
        
        # Generate unique storage path
        doc_id = str(uuid4())
        relative_path = f"{doc_id}{ext}"
        storage_path = settings.upload_path / relative_path
        
        # Save file to local storage
        storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(storage_path, "wb") as f:
            f.write(file_content)
        
        # Create document record
        document = Document(
            id=doc_id,
            user_id=user_id,
            original_filename=filename,
            storage_path=str(storage_path),
            status=DocumentStatus.UPLOADING,
            file_size_bytes=file_size,
            upload_time=datetime.now(timezone.utc),
        )
        
        self.db.add(document)
        await self.db.flush()
        
        return document
    
    async def get_document(self, document_id: str) -> Document | None:
        """Get a document by ID."""
        result = await self.db.execute(
            select(Document).where(Document.id == document_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_documents(self, user_id: str, limit: int = 50, offset: int = 0) -> list[Document]:
        """Get all documents for a user."""
        result = await self.db.execute(
            select(Document)
            .where(Document.user_id == user_id)
            .order_by(Document.upload_time.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())
    
    async def update_status(
        self, 
        document_id: str, 
        status: DocumentStatus,
        error_message: str | None = None,
    ) -> Document | None:
        """Update document status."""
        document = await self.get_document(document_id)
        if not document:
            return None
        
        document.status = status
        if error_message:
            document.error_message = error_message
        
        # Update timestamps based on status
        now = datetime.now(timezone.utc)
        if status == DocumentStatus.REVIEWING:
            document.review_start_time = now
        elif status in (DocumentStatus.COMPLETED, DocumentStatus.FAILED):
            document.review_end_time = now
        
        await self.db.flush()
        return document
    
    async def set_markdown_path(self, document_id: str, markdown_path: str) -> Document | None:
        """Set the markdown path for a document."""
        document = await self.get_document(document_id)
        if not document:
            return None
        
        document.markdown_path = markdown_path
        await self.db.flush()
        return document
    
    async def get_markdown_content(self, document_id: str) -> str | None:
        """Get markdown content for a document."""
        document = await self.get_document(document_id)
        if not document or not document.markdown_path:
            return None
        
        markdown_file = Path(document.markdown_path)
        if not markdown_file.exists():
            return None
        
        return markdown_file.read_text(encoding="utf-8")
    
    async def delete_document(self, document_id: str) -> bool:
        """Delete a document and its files."""
        document = await self.get_document(document_id)
        if not document:
            return False
        
        # Delete files
        for path_attr in ["storage_path", "markdown_path", "converted_path"]:
            path_str = getattr(document, path_attr)
            if path_str:
                path = Path(path_str)
                if path.exists():
                    path.unlink()
        
        # Delete database record
        await self.db.delete(document)
        await self.db.flush()
        
        return True
