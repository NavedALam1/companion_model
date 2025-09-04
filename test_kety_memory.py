import asyncio
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.characters.kety import KetyService
from app.api.schemas import MoodLevel

async def test_kety_memory():
    """Test Kety's memory system with conversation history"""
    print("Testing Kety's Memory System...")
    print("=" * 50)
    
    kety = KetyService()
    user_id = "test_user_123"
    session_id = "test_session_456"
    
    # Test conversation flow
    conversations = [
        "Hey Kety! Kaise ho?",
        "Mera naam Rahul hai",
        "Mujhe movies dekhna bahut pasand hai",
        "Aaj bahut udaas hun yaar",
        "Kal movie dekhne jaa raha hun",
        "mai ne apna naam kya btaya tha tumhe"
    ]
    
    for i, message in enumerate(conversations, 1):
        print(f"\n--- Conversation {i} ---")
        print(f"User: {message}")
        print("-" * 30)
        
        try:
            # Detect emotion
            mood = await kety.detect_emotion(message)
            print(f"Detected mood: {mood}")
            
            # Generate response with memory
            response = await kety.generate_response(
                user_message=message,
                user_id=user_id,
                session_id=session_id,
                mood_level=mood
            )
            
            print(f"Kety: {response}")
            
        except Exception as e:
            print(f"Error: {str(e)}")
            print(f"Error type: {type(e)}")

if __name__ == "__main__":
    asyncio.run(test_kety_memory()) 