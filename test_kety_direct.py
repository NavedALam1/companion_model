import asyncio
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.characters.kety import KetyService
from app.api.schemas import MoodLevel

async def test_kety_direct():
    """Test Kety service directly"""
    print("Testing Kety Service Directly...")
    print("=" * 50)
    
    kety = KetyService()
    
    # Test messages
    test_messages = [
        "Hey Kety! Kaise ho?",
        "Mera birthday koi celebrate nhi krta h",
        "Aaj bahut udaas hun yaar"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\nTest {i}: {message}")
        print("-" * 30)
        
        try:
            # Detect emotion
            mood = await kety.detect_emotion(message)
            print(f"Detected mood: {mood}")
            
            # Generate response
            response = await kety.generate_response(
                user_message=message,
                user_id="test_user",
                session_id="test_session",
                mood_level=mood
            )
            
            print(f"Kety's response: {response}")
            
        except Exception as e:
            print(f"Error: {str(e)}")
            print(f"Error type: {type(e)}")

if __name__ == "__main__":
    asyncio.run(test_kety_direct()) 