#!/usr/bin/env python3
"""
Test script for AI-powered mood detection using Azure OpenAI.
"""

import asyncio
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.mood import MoodService
from app.api.schemas import MoodLevel

async def test_ai_mood_detection():
    """Test the enhanced AI-powered mood detection."""
    print("🧪 Testing AI-Powered Mood Detection")
    print("=" * 50)
    
    mood_service = MoodService()
    
    # Test messages with different emotions
    test_messages = [
        # Happy messages
        "Hey! I'm feeling great today! 😊",
        "Mast hai yaar, kya scene hai?",
        "I got the job! I'm so excited!",
        "Bahut khush hun aaj",
        
        # Sad messages
        "I'm feeling really down today",
        "Bahut udaas hun yaar",
        "Nothing seems to work anymore",
        "Kuch samajh nahi aa raha",
        
        # Anxious messages
        "I'm worried about my exam tomorrow",
        "Thoda tension hai yaar",
        "I don't know what to do",
        "Chinta ho rahi hai",
        
        # Stressed messages
        "I'm so overwhelmed with work",
        "Preshaan hun yaar",
        "Too much pressure at office",
        "Thak gaya hun main",
        
        # Angry messages
        "I'm so frustrated with everything",
        "Gussa aa raha hai",
        "This is ridiculous!",
        "Naraz hun main",
        
        # Neutral messages
        "Hello, how are you?",
        "Kya haal hai?",
        "Just checking in",
        "Normal day today"
    ]
    
    print(f"📝 Testing {len(test_messages)} different messages...")
    print()
    
    for i, message in enumerate(test_messages, 1):
        print(f"--- Test {i}: '{message}' ---")
        
        try:
            # Test AI mood detection
            ai_mood = await mood_service.detect_mood_ai(message)
            print(f"🤖 AI Detection: {ai_mood}")
            
            # Test keyword fallback
            keyword_mood = await mood_service.detect_mood_keywords(message)
            print(f"🔍 Keyword Detection: {keyword_mood}")
            
            # Test combined detection
            combined_mood = await mood_service.detect_mood(message)
            print(f"🎯 Combined Detection: {combined_mood}")
            
            # Show if they match
            if ai_mood == keyword_mood:
                print("✅ AI and Keyword detection match!")
            else:
                print("⚠️  AI and Keyword detection differ")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("-" * 40)
    
    print("\n🎉 AI Mood Detection Test Completed!")
    print("\n💡 Benefits of AI-powered mood detection:")
    print("   - Understands context and tone")
    print("   - Handles cultural expressions (Hinglish)")
    print("   - Detects subtle emotional indicators")
    print("   - More accurate than keyword matching")
    print("   - Fallback to keywords if AI fails")

if __name__ == "__main__":
    asyncio.run(test_ai_mood_detection())