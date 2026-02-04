"""NER (Named Entity Recognition) module using Pororo."""
import logging
from typing import Any

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class NERService:
    """Named Entity Recognition service wrapper."""
    
    def __init__(self):
        self.ner = None
        self._initialize_model()

    def _initialize_model(self):
        """Initialize Pororo NER model."""
        try:
            # Pororo 라이브러리가 설치되어 있는지 확인하고 로드
            # 실제 운영 환경에서는 초기화 시간이 걸리므로 앱 시작 시 로드하거나 지연 로딩
            from pororo import Pororo
            self.ner = Pororo(task="ner", lang="ko")
            logger.info("Pororo NER model initialized successfully.")
        except ImportError:
            logger.warning("Pororo library not found. NER functionality will work in MOCK mode.")
        except Exception as e:
            logger.error(f"Failed to initialize Pororo NER: {str(e)}")
            self.ner = None

    def analyze(self, text: str) -> list[tuple[str, str]]:
        """
        Analyze text and return named entities.
        
        Returns:
            list of (word, tag) tuples
        """
        if not text:
            return []

        if self.ner:
            try:
                return self.ner(text)
            except Exception as e:
                logger.error(f"NER analysis failed: {str(e)}")
                return []
        else:
            # Mock implementation for development without heavy libraries
            return self._mock_analyze(text)

    def _mock_analyze(self, text: str) -> list[tuple[str, str]]:
        """Simple rule-based mock NER for testing."""
        results = []
        words = text.split()
        for word in words:
            if "원" in word or "금액" in word:
                results.append((word, "QUANTITY"))
            elif "질병" in word or "암" in word:
                results.append((word, "DISEASE"))
            else:
                results.append((word, "O"))
        return results


# Global instance
ner_service = NERService()
