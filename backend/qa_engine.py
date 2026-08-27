"""Question detection and answering using Claude API."""
import logging
import hashlib
from anthropic import Anthropic
from typing import Optional, Dict
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class QAEngine:
    """Detects questions and generates concise answers using Claude."""
    
    SYSTEM_PROMPT = """You are monitoring a live meeting transcript. Your task is to:
1. Determine if the transcript chunk contains a question being asked
2. If yes, provide a concise, helpful answer in 1-3 sentences
3. If no question is present, respond with exactly: NONE

Focus on:
- Questions directed at the group or individuals
- Requests for information or clarification
- Direct inquiries that need responses

Keep answers brief, clear, and actionable - this is for quick reference during a live meeting."""
    
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514", max_tokens: int = 150):
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens
        
        self.recent_questions: Dict[str, datetime] = {}
        self.dedup_window = timedelta(minutes=2)
        
        logger.info(f"QA Engine initialized with model: {model}")
    
    def _hash_question(self, text: str) -> str:
        """Create a hash of the question for deduplication."""
        normalized = " ".join(text.lower().split())
        return hashlib.md5(normalized.encode()).hexdigest()[:12]
    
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
        
        self.recent_questions[question_hash] = now
        return False
    
    async def process_transcript(self, transcript: str) -> Optional[Dict[str, str]]:
        """Process transcript chunk and return Q&A if question detected."""
        if not transcript or len(transcript.strip()) < 10:
            return None
        
        if self._is_duplicate(transcript):
            return None
        
        try:
            logger.debug(f"Processing transcript: {transcript[:100]}...")
            
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.SYSTEM_PROMPT,
                messages=[{
                    "role": "user",
                    "content": f"Transcript chunk:\n\n{transcript}"
                }]
            )
            
            response = message.content[0].text.strip()
            
            if response == "NONE" or not response:
                logger.debug("No question detected")
                return None
            
            logger.info(f"Question detected and answered")
            return {
                "question": transcript,
                "answer": response,
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error in QA processing: {e}")
            return None
