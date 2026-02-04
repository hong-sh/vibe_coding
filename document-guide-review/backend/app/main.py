"""FastAPI main application."""
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import documents, guides, reviews, users
from app.core.config import get_settings
from app.core.database import engine, async_session_maker
from app.core.queue import RabbitMQClient
from app.workers.document_worker import DocumentWorker

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events."""
    # Startup
    settings.ensure_storage_dirs()
    # Engine created on module import
    
    # Initialize RabbitMQ and Worker
    # mq_client = RabbitMQClient() # We should use the singleton pattern if possible or make verify it works
    # Actually queue.py has 'mq_client = RabbitMQClient()' at the bottom. Using that singleton is better.
    from app.core.queue import mq_client
    await mq_client.connect()
    app.state.mq_client = mq_client
    
    # Initialize Worker
    # DocumentWorker expects a callable that returns an async session context manager
    document_worker = DocumentWorker(async_session_maker)
    
    # Start consuming
    # We should run this as a background task
    import asyncio
    asyncio.create_task(mq_client.consume("document.uploaded", document_worker.handle_message))
    
    yield
    
    # Shutdown
    await mq_client.close()
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="보험 기초서류 표준 가이드 검토 시스템",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unhandled exceptions."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": 500,
            "error": "Internal Server Error",
            "message": str(exc) if settings.debug else "An unexpected error occurred",
            "path": str(request.url.path),
        },
    )


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }


# Include routers
app.include_router(documents.router, prefix=settings.api_v1_prefix)
app.include_router(reviews.router, prefix=settings.api_v1_prefix)
app.include_router(guides.router, prefix=settings.api_v1_prefix)
app.include_router(users.router, prefix=settings.api_v1_prefix)


@app.get("/", tags=["root"])
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs" if settings.debug else "Documentation disabled in production",
    }
