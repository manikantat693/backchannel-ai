"""Demo mode for Backchannel AI - simulates audio capture without hardware."""
import asyncio
import logging
from typing import Callable, Optional
import random

logger = logging.getLogger(__name__)


class DemoAudioSimulator:
    """Simulates audio capture with pre-defined questions for demo purposes."""
    
    DEMO_QUESTIONS = [
        "What is the deadline for this project?",
        "Can someone explain the budget allocation?",
        "How do we handle the integration with the legacy system?",
        "What are the key milestones for Q3?",
        "Who is responsible for the security audit?",
        "Can we discuss the performance metrics?",
        "What's the timeline for the beta release?",
        "How should we prioritize the feature requests?",
        "What are the testing requirements?",
        "Can someone clarify the deployment process?",
    ]
    
    def __init__(self, interval: float = 30.0):
        """
        Initialize demo simulator.
        
        Args:
            interval: Seconds between simulated questions
        """
        self.interval = interval
        self.is_running = False
        self.callback: Optional[Callable] = None
        self.question_index = 0
    
    async def start(self, on_transcript_ready: Callable[[str], None]):
        """Start simulating questions."""
        self.callback = on_transcript_ready
        self.is_running = True
        
        logger.info("🎭 Demo mode started - simulating meeting questions")
        logger.info(f"📋 Will simulate a question every {self.interval} seconds")
        
        asyncio.create_task(self._simulate_questions())
    
    async def _simulate_questions(self):
        """Simulate questions being asked in a meeting."""
        await asyncio.sleep(5)  # Initial delay
        
        while self.is_running:
            question = self.DEMO_QUESTIONS[self.question_index % len(self.DEMO_QUESTIONS)]
            self.question_index += 1
            
            logger.info(f"🎤 Simulated question: {question}")
            
            if self.callback:
                try:
                    await self.callback(question)
                except Exception as e:
                    logger.error(f"Error in demo callback: {e}")
            
            await asyncio.sleep(self.interval)
    
    def stop(self):
        """Stop the demo simulator."""
        self.is_running = False
        logger.info("🎭 Demo mode stopped")
