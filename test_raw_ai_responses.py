#!/usr/bin/env python3
"""
Test script to see raw AI responses for mood detection.
"""

import asyncio
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.mood import MoodService
from app.tasks import get_healthy_deployment_config
import openai

async def test_raw_ai_responses():
    """Test to see raw AI responses for mood detection."""
    print("🔍 Testing Raw AI Responses for Mood Detection")
    print("=" * 60)
    
    # Test messages with different emotions
    test_messages = [
        "Hey! I'm feeling great today! 😊",
        "Mast hai yaar, kya scene hai?",
        "I got the job! I'm so excited!",
        "Bahut khush hun aaj",
        "I'm feeling really down today",
        "Bahut udaas hun yaar",
        "I'm worried about my exam tomorrow",
        "Thoda tension hai yaar",
        "I'm so overwhelmed with work",
        "Preshaan hun yaar",
        "I'm so frustrated with everything",
        "Gussa aa raha hai",
        "Hello, how are you?",
        "Kya haal hai?"
    ]
    
    print(f"📝 Testing {len(test_messages)} different messages...")
    print()
    
    for i, message in enumerate(test_messages, 1):
        print(f"--- Test {i}: '{message}' ---")
        
        try:
            # Get deployment config
            deployment_config = get_healthy_deployment_config()
            
            # Configure Azure OpenAI client
            openai.api_type = "azure"
            openai.api_key = deployment_config["api_key"]
            openai.api_base = deployment_config["api_base"]
            openai.api_version = "2023-12-01-preview"
            
            # Create mood detection prompt
            prompt = f"""
            Analyze the emotional tone of this message and respond with ONLY the mood level.
            
            Message: "{message}"
            
            Respond with ONLY one of these mood levels:
            - HAPPY (positive, joyful, excited)
            - SAD (negative, down, depressed)
            - ANXIOUS (worried, nervous, tense)
            - STRESSED (overwhelmed, pressured, exhausted)
            - ANGRY (frustrated, irritated, mad)
            - NEUTRAL (calm, normal, indifferent)
            
            Mood level:"""
            
            # Call Azure OpenAI
            response = await openai.ChatCompletion.acreate(
                deployment_id=deployment_config["deployment_name"],
                messages=[
                    {"role": "system", "content": "You are an emotion detection expert. Respond with ONLY the mood level."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=10,
                temperature=0.1
            )
            
            raw_response = response.choices[0].message.content.strip()
            print(f"🤖 Raw AI Response: '{raw_response}'")
            print(f"📊 Response Length: {len(raw_response)} characters")
            print(f"🔤 Uppercase: '{raw_response.upper()}'")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("-" * 50)
    
    print("\n🎉 Raw AI Response Test Completed!")

if __name__ == "__main__":
    asyncio.run(test_raw_ai_responses())
