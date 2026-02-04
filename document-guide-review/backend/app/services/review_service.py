"""Guide review service implementing core business logic."""
import re
import logging
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.models import (
    Document,
    DocumentStatus,
    Guide,
    GuideRule,
    GuideType,
    ReviewResult,
    UserDecision,
    ViolationType,
    CodeMapping,
)
from app.services.ai.ner_module import ner_service
from app.services.ai.embedding_module import embedding_service
from app.services.ai.llm_module import llm_service
from app.services.document_service import DocumentService

settings = get_settings()
logger = logging.getLogger(__name__)


class ReviewService:
    """Service for reviewing documents against standard guides."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.doc_service = DocumentService(db)

    async def start_review(self, document_id: str) -> bool:
        """Start the review process for a document."""
        document = await self.doc_service.get_document(document_id)
        if not document:
            logger.error(f"Document {document_id} not found")
            return False
            
        try:
            # Update status
            await self.doc_service.update_status(document_id, DocumentStatus.REVIEWING)
            
            # Load markdown content
            content = await self.doc_service.get_markdown_content(document_id)
            if not content:
                raise ValueError("Markdown content is empty")
                
            # Pre-calc NER for the whole document (optimization)
            # For very large docs, we might want to split by page or chunk
            entities = ner_service.analyze(content)
            
            # Get active guides
            guides = await self._get_active_guides()
            
            total_violations = 0
            
            for guide in guides:
                for rule in guide.rules:
                    if not rule.is_active:
                        continue
                        
                    violations = await self._check_rule(content, rule, entities)
                    
                    for v in violations:
                        review_result = ReviewResult(
                            document_id=document_id,
                            guide_rule_id=rule.id,
                            violation_type=ViolationType(guide.type.value),
                            violated_text=v["text"],
                            suggested_fix=v.get("fix"),
                            location=v["location"],
                            review_comment=v.get("comment"),
                            similarity_score=v.get("score"),
                            user_decision=UserDecision.PENDING,
                        )
                        self.db.add(review_result)
                        total_violations += 1
                        
            await self.db.flush()
            
            # Update status to completed
            await self.doc_service.update_status(document_id, DocumentStatus.COMPLETED)
            logger.info(f"Review completed for {document_id}. Found {total_violations} violations.")
            return True
            
        except Exception as e:
            logger.error(f"Review failed for {document_id}: {str(e)}")
            await self.doc_service.update_status(document_id, DocumentStatus.FAILED, error_message=str(e))
            return False

    async def _get_active_guides(self) -> list[Guide]:
        """Fetch all active guides with their rules."""
        result = await self.db.execute(
            select(Guide).where(Guide.is_active == True)
        )
        guides = result.scalars().all()
        
        # Ensure rules are loaded (eager loading is safer but lazy is default)
        # Here assuming lazy loading works within async session or configured in relationship
        for guide in guides:
            await self.db.refresh(guide, ["rules"])
            
        return list(guides)

    async def _check_rule(
        self, 
        content: str, 
        rule: GuideRule, 
        entities: list[tuple[str, str]]
    ) -> list[dict[str, Any]]:
        """Dispatch rule check based on guide type."""
        guide_type = rule.guide.type
        
        if guide_type == GuideType.PATTERN:
            return await self._check_pattern_rule(content, rule)
        elif guide_type == GuideType.EXPRESSION:
            return await self._check_expression_rule(content, rule, entities)
        elif guide_type == GuideType.CODE_MAPPING:
            return await self._check_code_mapping_rule(content, rule, entities)
        elif guide_type == GuideType.FORBIDDEN_PHRASE:
            return await self._check_forbidden_phrase_rule(content, rule)
            
        return []

    async def _check_pattern_rule(self, content: str, rule: GuideRule) -> list[dict[str, Any]]:
        """Check pattern compliance using Regex and Embedding."""
        violations = []
        rule_data = rule.rule_content
        regex = rule_data.get("regex")
        pattern_text = rule_data.get("pattern_text")
        
        # 1. Regex searching
        if regex:
            for match in re.finditer(regex, content):
                # Calculate location (naive implementation)
                start, end = match.span()
                line_num = content.count('\n', 0, start) + 1
                
                # Verify with embedding if pattern text exists
                score = 1.0
                if pattern_text:
                    score = embedding_service.get_similarity(match.group(), pattern_text)
                    if score < settings.pattern_similarity_threshold:
                        continue  # Skip if similarity is low (meaning it might not be relevant)
                
                violations.append({
                    "text": match.group(),
                    "fix": rule_data.get("example"),
                    "location": {
                        "page": 1, # Placeholder, needs page parsing logic
                        "line_num": line_num,
                        "start_offset": start,
                        "end_offset": end
                    },
                    "comment": "패턴 형식이 일치하지 않거나 누락되었습니다.",
                    "score": score
                })
                
        return violations

    async def _check_expression_rule(
        self, 
        content: str, 
        rule: GuideRule, 
        entities: list[tuple[str, str]]
    ) -> list[dict[str, Any]]:
        """Check expression standards using NER."""
        violations = []
        rule_data = rule.rule_content
        target = rule_data.get("target")  # e.g., "금액", "연령"
        standard_format = rule_data.get("standard_format")
        
        # Map target to NER tags (Naive mapping)
        target_tag = "QUANTITY" if target == "금액" else "O"
        # In real-world, we need more sophisticated mapping or custom NER tags
        
        for word, tag in entities:
            if tag == target_tag:
                # Check if word follows standard format
                # This is simplified. Real logic needs regex matching against the word
                if target == "금액" and "천원" not in word and "원" in word:
                     # Example: 10000원 -> violation, should be 10천원
                     violations.append({
                        "text": word,
                        "fix": f"{word.replace('원', '')}천원 (예시)",
                        "location": {"page": 1, "line_num": 0, "start_offset": 0, "end_offset": 0},
                        "comment": f"{target} 표기 방식이 표준({standard_format})과 다릅니다.",
                        "score": 1.0
                    })
        
        return violations

    async def _check_code_mapping_rule(
        self, 
        content: str, 
        rule: GuideRule, 
        entities: list[tuple[str, str]]
    ) -> list[dict[str, Any]]:
        """Check code mappings."""
        # TODO: Implement full logic with DB lookup for CodeMapping table
        return []

    async def _check_forbidden_phrase_rule(self, content: str, rule: GuideRule) -> list[dict[str, Any]]:
        """Check forbidden phrases using Embedding and LLM."""
        violations = []
        rule_data = rule.rule_content
        phrase = rule_data.get("phrase")
        
        if not phrase:
            return []
            
        # 1. Simple text search first (optimization)
        if phrase in content:
            # Find all occurrences
            start = 0
            while True:
                idx = content.find(phrase, start)
                if idx == -1:
                    break
                    
                line_num = content.count('\n', 0, idx) + 1
                violations.append({
                    "text": phrase,
                    "fix": rule_data.get("alternatives", ["삭제"])[0],
                    "location": {
                         "page": 1,
                         "line_num": line_num,
                         "start_offset": idx,
                         "end_offset": idx + len(phrase)
                    },
                    "comment": f"금지된 표현입니다: {rule_data.get('reason')}",
                    "score": 1.0
                })
                start = idx + 1
                
        # 2. Semantic search using LLM/Embedding could be added here for variations
        
        return violations
