"""Question detection and answering using Claude API — cost-optimized."""
import logging
import hashlib
import re
from anthropic import Anthropic
from typing import Optional, Dict
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Cheap local gate: skip Claude unless transcript looks like a question
QUESTION_CUES = re.compile(
    r"\?|"
    r"\b(what|why|how|when|where|who|which|whose|whom)\b|"
    r"\b(can|could|would|should|will|do|does|did|is|are|was|were|"
    r"have|has|had|may|might)\s+(you|we|i|they|anyone|someone|somebody)\b|"
    r"\b(explain|clarify|tell me|any idea|thoughts on)\b",
    re.IGNORECASE,
)


class QAEngine:
    """Detects questions and generates concise answers using Claude."""
    
    SYSTEM_PROMPT = """You monitor a live meeting transcript. Be brief.
If the chunk contains a question, answer in 1-2 short sentences.
If no question, respond with exactly: NONE"""
    
    def __init__(
        self,
        api_key: str,
        model: str = "claude-haiku-4-5-20251001",
        max_tokens: int = 80,
        dedup_minutes: float = 5.0,
    ):
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens
        
        self.recent_questions: Dict[str, datetime] = {}
        self.dedup_window = timedelta(minutes=dedup_minutes)
        self.api_calls = 0
        self.skipped_local = 0
        
        logger.info(f"QA Engine initialized with model: {model} (cost-optimized)")
    
    def _looks_like_question(self, text: str) -> bool:
        """Local filter — avoid API cost when no question signals."""
        return bool(QUESTION_CUES.search(text))
    
    def _hash_question(self, text: str) -> str:
        """Create a hash of the question for deduplication."""
        normalized = " ".join(text.lower().split())
        # Soft similarity: keep first 80 chars so near-duplicates match
        return hashlib.md5(normalized[:80].encode()).hexdigest()[:12]
    
    def _is_duplicate(self, text: str) -> bool:
        """Check if this question was recently answered."""
        question_hash = self._hash_question(text)
        now = datetime.now()
        
        self.recent_questions = {
            h: t for h, t in self.recent_questions.items()
            if now - t < self.dedup_window
        }
        
        if question_hash in self.recent_questions:
            logger.debug(f"Duplicate question detected: {text[:50]}...")
            return True
        
        return False
    
    def _mark_answered(self, text: str) -> None:
        self.recent_questions[self._hash_question(text)] = datetime.now()
    
    async def process_transcript(self, transcript: str) -> Optional[Dict[str, str]]:
        """Process transcript chunk and return Q&A if question detected."""
        if not transcript or len(transcript.strip()) < 10:
            return None
        
        if self._is_duplicate(transcript):
            return None
        
        # Cost gate: never call Claude unless it looks like a question
        if not self._looks_like_question(transcript):
            self.skipped_local += 1
            logger.debug(f"Local filter skipped (not a question): {transcript[:60]}...")
            return None
        
        try:
            logger.debug(f"Processing transcript: {transcript[:100]}...")
            
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.SYSTEM_PROMPT,
                messages=[{
                    "role": "user",
                    "content": transcript[:500]  # Cap input tokens
                }]
            )
            self.api_calls += 1
            
            response = message.content[0].text.strip()
            
            if response == "NONE" or not response:
                logger.debug("No question detected by Claude")
                return None
            
            self._mark_answered(transcript)
            logger.info(f"Question detected and answered (API calls: {self.api_calls})")
            return {
                "question": transcript,
                "answer": response,
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error in QA processing: {e}")
            return None
    
    def stats(self) -> Dict:
        return {
            "api_calls": self.api_calls,
            "skipped_local": self.skipped_local,
            "cached_hashes": len(self.recent_questions),
        }
