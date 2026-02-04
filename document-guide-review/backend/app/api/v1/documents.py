"""Document API endpoints."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks, status, Query
from fastapi.responses import FileResponse, PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_user, get_db, CurrentUser, DocService
from app.models.models import User, Document, ReviewResult
from app.schemas.schemas import DocumentResponse, DocumentUploadResponse, DocumentStatusResponse
from app.services.document_service import DocumentService
from app.services.conversion_service import ConversionService
from app.core.queue import RabbitMQClient

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Upload a document for review",
    description="Upload a PDF or Word document. The document will be queued for processing.",
)
async def upload_document(
    current_user: CurrentUser,
    document_service: DocService,
    file: Annotated[UploadFile, File(description="PDF or Word document to upload")],
) -> DocumentUploadResponse:
    """Upload a document for standard guide review."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )
    
    try:
        file_content = await file.read()
        document = await document_service.upload_document(
            user_id=current_user.id,
            filename=file.filename,
            file_content=file_content,
        )
        
        # Queue document for processing via RabbitMQ
        from app.core.queue import mq_client
        await mq_client.publish("document.uploaded", {"document_id": document.id})
        
        return DocumentUploadResponse(
            id=document.id,
            status=document.status,
            message=f"Document '{file.filename}' uploaded successfully. Processing will begin shortly.",
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    "/{document_id}/status",
    response_model=DocumentStatusResponse,
    summary="Get document processing status",
)
async def get_document_status(
    document_id: str,
    current_user: CurrentUser,
    document_service: DocService,
) -> DocumentStatusResponse:
    """Get the current processing status of a document."""
    document = await document_service.get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    # Ensure user owns the document or is admin
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    return DocumentStatusResponse(
        id=document.id,
        status=document.status,
        original_filename=document.original_filename,
        upload_time=document.upload_time,
        review_start_time=document.review_start_time,
        review_end_time=document.review_end_time,
        error_message=document.error_message,
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
    summary="Get document details",
)
async def get_document(
    document_id: str,
    current_user: CurrentUser,
    document_service: DocService,
) -> DocumentResponse:
    """Get full details of a document."""
    document = await document_service.get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    return DocumentResponse.model_validate(document)


@router.get(
    "/{document_id}/markdown",
    response_class=PlainTextResponse,
    summary="Get parsed markdown content",
)
async def get_document_markdown(
    document_id: str,
    current_user: CurrentUser,
    document_service: DocService,
) -> PlainTextResponse:
    """Get the markdown content of a parsed document."""
    document = await document_service.get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    markdown_content = await document_service.get_markdown_content(document_id)
    
    if markdown_content is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Markdown content not available. Document may still be processing.",
        )
    
    return PlainTextResponse(content=markdown_content, media_type="text/markdown")


@router.get(
    "/{document_id}/download",
    response_class=FileResponse,
    summary="Download converted document",
)
async def download_document(
    document_id: str,
    current_user: CurrentUser,
    document_service: DocService,
) -> FileResponse:
    """Download the converted document."""
    document = await document_service.get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    if not document.converted_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Converted document not available. Please complete the conversion process first.",
        )
    
    from pathlib import Path
    file_path = Path(document.converted_path)
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Converted file not found on server",
        )
    
    return FileResponse(
        path=file_path,
        filename=f"converted_{document.original_filename}",
        media_type="application/octet-stream",
    )


@router.get(
    "",
    response_model=list[DocumentStatusResponse],
    summary="List user's documents",
)
async def list_documents(
    current_user: CurrentUser,
    document_service: DocService,
    limit: int = 50,
    offset: int = 0,
) -> list[DocumentStatusResponse]:
    """List all documents for the current user."""
    documents = await document_service.get_user_documents(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )
    
    return [
        DocumentStatusResponse(
            id=doc.id,
            status=doc.status,
            original_filename=doc.original_filename,
            upload_time=doc.upload_time,
            review_start_time=doc.review_start_time,
            review_end_time=doc.review_end_time,
            error_message=doc.error_message,
        )
        for doc in documents
    ]


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a document",
)
async def delete_document(
    document_id: str,
    current_user: CurrentUser,
    document_service: DocService,
) -> None:
    """Delete a document and all its associated files."""
    document = await document_service.get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    roles = current_user.roles.get("roles", []) if current_user.roles else []
    if document.user_id != current_user.id and "ADMIN" not in roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    await document_service.delete_document(document_id)


@router.get("/{document_id}/report", response_class=FileResponse)
async def download_report(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = None,  # Removing Depends/default issue. Actually Annotated handles injection.
):
    """Download review report as Word document."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
        
    # Get reviews
    result = await db.execute(select(ReviewResult).where(ReviewResult.document_id == document_id))
    reviews = result.scalars().all()
    
    conversion_service = ConversionService(db)
    try:
        remote_path = await conversion_service.generate_review_report(document, reviews)
        return FileResponse(
            path=remote_path, 
            filename=f"Report_{document.original_filename}.docx",
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")
