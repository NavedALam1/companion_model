import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
import openai
from tenacity import retry, stop_after_attempt, wait_exponential

from app.api.schemas import MoodLevel
from app.characters.kety import KetyService  # Changed to KetyService
from app.tasks import get_healthy_deployment_config

logger = logging.getLogger(__name__)

class MoodService:
    def __init__(self):
        self.ai_service = KetyService()  # Changed to KetyService
        self.mood_storage = {}  # In-memory storage

        # Get healthy deployment configuration for Azure OpenAI
        deployment_config = get_healthy_deployment_config()
        
        # Configure Azure OpenAI for mood detection
        openai.api_type = "azure"
        openai.api_key = deployment_config["api_key"]
        openai.api_base = deployment_config["api_base"]
        openai.api_version = "2023-12-01-preview"
        self.deployment_name = deployment_config["deployment_name"]
        
        logger.info(f"Initialized MoodService with Azure OpenAI deployment: {self.deployment_name}")

    async def detect_mood_ai(self, message: str) -> MoodLevel:
        """Use Azure OpenAI to detect mood from message."""
        try:
            prompt = f"""
            Analyze the emotional tone of this message and respond with ONLY one of these mood levels:
            - HAPPY (for joy, excitement, positive feelings)
            - SAD (for sadness, depression, negative feelings)
            - ANXIOUS (for worry, anxiety, nervousness)
            - STRESSED (for overwhelm, pressure, stress)
            - ANGRY (for frustration, anger, irritation)
            - NEUTRAL (for normal, calm, indifferent feelings)

            Message: "{message}"
            
            Respond with only the mood level (e.g., HAPPY, SAD, etc.):
            """

            response = await openai.ChatCompletion.acreate(
                deployment_id=self.deployment_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=10
            )
            
            ai_mood = response.choices[0].message.content.strip().upper()
            logger.info(f"AI detected mood: {ai_mood} for message: '{message}'")
            
            # Use enhanced mapping to handle various AI responses
            mapped_mood = self._map_ai_mood_to_enum(ai_mood)
            if mapped_mood != MoodLevel.NEUTRAL or ai_mood in ['NEUTRAL', 'CALM', 'OKAY', 'FINE', 'NORMAL']:
                return mapped_mood
            else:
                logger.warning(f"AI returned unknown mood level: {ai_mood}, falling back to keyword detection")
                return await self.detect_mood_keywords(message)
                
        except Exception as e:
            logger.error(f"Error in AI mood detection: {e}")
            return await self.detect_mood_keywords(message)

    def _map_ai_mood_to_enum(self, ai_mood: str) -> MoodLevel:
        """Map AI-detected mood to our MoodLevel enum."""
        ai_mood_upper = ai_mood.upper().strip()
        
        # Enhanced mapping for AI-detected moods
        mood_mapping = {
            # Happy variations
            'HAPPY': MoodLevel.HAPPY,
            'VERY_HAPPY': MoodLevel.HAPPY,
            'EXCITED': MoodLevel.HAPPY,
            'JOYFUL': MoodLevel.HAPPY,
            'ELATED': MoodLevel.HAPPY,
            'THRILLED': MoodLevel.HAPPY,
            
            # Sad variations
            'SAD': MoodLevel.SAD,
            'VERY_SAD': MoodLevel.SAD,
            'DEPRESSED': MoodLevel.SAD,
            'DOWN': MoodLevel.SAD,
            'MELANCHOLY': MoodLevel.SAD,
            
            # Anxious variations
            'ANXIOUS': MoodLevel.ANXIOUS,
            'WORRIED': MoodLevel.ANXIOUS,
            'NERVOUS': MoodLevel.ANXIOUS,
            'ANXIOUS': MoodLevel.ANXIOUS,
            
            # Stressed variations
            'STRESSED': MoodLevel.STRESSED,
            'OVERWHELMED': MoodLevel.STRESSED,
            'PRESSURE': MoodLevel.STRESSED,
            'TENSE': MoodLevel.STRESSED,
            
            # Angry variations
            'ANGRY': MoodLevel.ANGRY,
            'FRUSTRATED': MoodLevel.ANGRY,
            'IRRITATED': MoodLevel.ANGRY,
            'MAD': MoodLevel.ANGRY,
            
            # Neutral variations
            'NEUTRAL': MoodLevel.NEUTRAL,
            'CALM': MoodLevel.NEUTRAL,
            'OKAY': MoodLevel.NEUTRAL,
            'FINE': MoodLevel.NEUTRAL,
            'NORMAL': MoodLevel.NEUTRAL,
        }
        
        return mood_mapping.get(ai_mood_upper, MoodLevel.NEUTRAL)

    async def detect_mood_keywords(self, message: str) -> MoodLevel:
        """Enhanced keyword-based mood detection with Hinglish support."""
        message_lower = message.lower()
        
        # Happy keywords (English + Hinglish)
        happy_keywords = [
            'happy', 'joy', 'excited', 'great', 'wonderful', 'amazing', 'fantastic',
            'mast', 'badiya', 'accha', 'khush', 'khushi', 'excellent', 'super',
            'awesome', 'brilliant', 'perfect', 'love', 'loving', 'enjoy'
        ]
        
        # Sad keywords (English + Hinglish)
        sad_keywords = [
            'sad', 'depressed', 'down', 'unhappy', 'miserable', 'upset',
            'udaas', 'dukh', 'dukhi', 'gham', 'ghamgeen', 'melancholy',
            'heartbroken', 'lonely', 'alone', 'hopeless'
        ]
        
        # Anxious keywords (English + Hinglish)
        anxious_keywords = [
            'worried', 'anxious', 'nervous', 'scared', 'fearful', 'afraid',
            'tension', 'preshaan', 'chinta', 'fikar', 'dar', 'khauf',
            'stress', 'pressure', 'concerned'
        ]
        
        # Stressed keywords (English + Hinglish)
        stressed_keywords = [
            'stressed', 'overwhelmed', 'exhausted', 'tired', 'burned out',
            'preshaan', 'thak', 'thaka', 'parishan', 'mushkil', 'difficult',
            'pressure', 'workload', 'busy', 'hectic'
        ]
        
        # Angry keywords (English + Hinglish)
        angry_keywords = [
            'angry', 'furious', 'mad', 'irritated', 'frustrated', 'annoyed',
            'gussa', 'krodh', 'naraz', 'upset', 'disappointed', 'hate',
            'fed up', 'sick of', 'tired of'
        ]
        
        # Check each mood category
        if any(word in message_lower for word in happy_keywords):
            return MoodLevel.HAPPY
        elif any(word in message_lower for word in sad_keywords):
            return MoodLevel.SAD
        elif any(word in message_lower for word in anxious_keywords):
            return MoodLevel.ANXIOUS
        elif any(word in message_lower for word in stressed_keywords):
            return MoodLevel.STRESSED
        elif any(word in message_lower for word in angry_keywords):
            return MoodLevel.ANGRY
        else:
            return MoodLevel.NEUTRAL

    async def detect_mood(self, message: str) -> MoodLevel:
        """Detect mood using AI first, fallback to keywords."""
        try:
            # Try AI detection first
            ai_mood = await self.detect_mood_ai(message)
            logger.info(f"AI mood detection result: {ai_mood}")
            return ai_mood
        except Exception as e:
            logger.error(f"AI mood detection failed: {e}, using keyword fallback")
            return await self.detect_mood_keywords(message)

    def store_mood(self, user_id: str, mood: MoodLevel, timestamp: Optional[datetime] = None):
        """Store mood data for a user."""
        if timestamp is None:
            timestamp = datetime.now()

            if user_id not in self.mood_storage:
                self.mood_storage[user_id] = []
            
        self.mood_storage[user_id].append({
            'mood': mood,
            'timestamp': timestamp
        })

        logger.info(f"Stored mood {mood} for user {user_id}")

    def get_mood_history(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get mood history for a user."""
        if user_id not in self.mood_storage:
            return []
        
        return self.mood_storage[user_id][-limit:]

    def get_mood_patterns(self, user_id: str) -> Dict[str, Any]:
        """Analyze mood patterns for a user."""
        history = self.get_mood_history(user_id, limit=50)
        
        if not history:
            return {'pattern': 'insufficient_data', 'most_common': None}
            
        # Count mood frequencies
        mood_counts = {}
        for entry in history:
            mood = entry['mood'].value
            mood_counts[mood] = mood_counts.get(mood, 0) + 1
            
        # Find most common mood
        most_common = max(mood_counts.items(), key=lambda x: x[1]) if mood_counts else None
        
        return {
            'pattern': 'analyzed',
            'most_common': most_common[0] if most_common else None,
            'total_entries': len(history),
            'mood_distribution': mood_counts
        }

# Global mood service instance
mood_service = MoodService() 