"""Embedding service using SentenceTransformers (bge-m3)."""
import logging
import time
from typing import Any

from sentence_transformers import SentenceTransformer
import torch

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class EmbeddingService:
    """Embedding generation service."""
    
    def __init__(self):
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._initialize_model()

    def _initialize_model(self):
        """Initialize SentenceTransformer model."""
        try:
            logger.info(f"Loading embedding model: {settings.embedding_model_name}")
            # 로컬 캐시 디렉토리 사용
            self.model = SentenceTransformer(
                settings.embedding_model_name,
                cache_folder=str(settings.embedding_cache_dir),
                device=self.device
            )
            logger.info(f"Embedding model loaded on {self.device}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {str(e)}")
            # Fallback or strict failure depending on requirements
            self.model = None

    def get_embedding(self, text: str) -> list[float]:
        """Generate embedding vector for a single text."""
        if not text:
            return []
            
        if self.model:
            try:
                # bge-m3 specific instruction for query might be needed depending on usage
                # For basic similarity, direct encoding is usually fine
                embeddings = self.model.encode([text], normalize_embeddings=True)
                return embeddings[0].tolist()
            except Exception as e:
                logger.error(f"Embedding generation failed: {str(e)}")
                return []
        else:
            logger.warning("Embedding model not loaded. Returning dummy vector.")
            return [0.0] * 1024  # Dummy vector

    def get_similarity(self, text1: str, text2: str) -> float:
        """Calculate cosine similarity between two texts."""
        if not self.model:
            return 0.0
            
        embeddings = self.model.encode([text1, text2], normalize_embeddings=True)
        similarity = self.model.similarity(embeddings[0], embeddings[1])
        return float(similarity.item())


# Global instance
embedding_service = EmbeddingService()
