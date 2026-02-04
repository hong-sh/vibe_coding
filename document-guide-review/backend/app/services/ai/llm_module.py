"""LLM service using LangChain and OpenAI-compatible API."""
import logging
from typing import Any

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from app.core.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


class LLMService:
    """LLM wrapper service."""
    
    def __init__(self):
        self.llm = None
        self._initialize_model()

    def _initialize_model(self):
        """Initialize LLM client."""
        try:
            if settings.llm_api_key == "your-api-key-here" or not settings.llm_api_key:
                logger.warning("LLM API key not configured. LLM features will be limited.")
                return

            self.llm = ChatOpenAI(
                base_url=settings.llm_api_base_url,
                api_key=settings.llm_api_key,
                model=settings.llm_model_name,
                temperature=0,
            )
            logger.info("LLM client initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize LLM client: {str(e)}")

    async def check_violation(self, text: str, rule: str, context: str = "") -> dict[str, Any]:
        """
        Check if text violates a specific rule using LLM.
        
        Returns:
            dict with 'is_violation' (bool) and 'reason' (str)
        """
        if not self.llm:
            return {"is_violation": False, "reason": "LLM not configured"}

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful compliant assistant for insurance documents."),
            ("user", """
            Check if the following text violates the given rule.
            
            Rule: {rule}
            Context: {context}
            
            Text to check: "{text}"
            
            Return JSON with:
            - is_violation: boolean
            - reason: string (brief explanation)
            - suggested_fix: string (optional, corrected text if violated)
            """)
        ])
        
        chain = prompt | self.llm | JsonOutputParser()
        
        try:
            result = await chain.ainvoke({
                "rule": rule,
                "context": context,
                "text": text
            })
            return result
        except Exception as e:
            logger.error(f"LLM check failed: {str(e)}")
            return {"is_violation": False, "reason": "LLM error"}

    async def expand_forbidden_phrases(self, phrase: str) -> list[str]:
        """Generate variations of a forbidden phrase."""
        if not self.llm:
            return [phrase]

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an assistant that helps identify variations of forbidden phrases in Korean insurance documents."),
            ("user", """
            Generate 5 variations or synonyms for the following forbidden phrase that might appear in documents.
            Only return a JSON list of strings.
            
            Forbidden phrase: "{phrase}"
            """)
        ])
        
        chain = prompt | self.llm | JsonOutputParser()
        
        try:
            result = await chain.ainvoke({"phrase": phrase})
            if isinstance(result, list):
                return result
            # Handle case where result might be wrapped in a dict
            return result.get("variations", [phrase])
        except Exception as e:
            logger.error(f"LLM expansion failed: {str(e)}")
            return [phrase]


# Global instance
llm_service = LLMService()
