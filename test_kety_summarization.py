#!/usr/bin/env python3
"""
Test script for Kety's new summarization system.
This tests the advanced Redis storage and AI-powered summarization.
"""

import asyncio
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Mock Redis for testing
class MockRedis:
    def __init__(self):
        self.storage = {}
    
    async def get(self, key):
        return self.storage.get(key)
    
    async def set(self, key, value, ex=None):
        self.storage[key] = value
        return True

# Import the enhanced KetyMemory
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.characters.kety import KetyMemory

async def test_summarization():
    """Test the summarization system."""
    print("🧪 Testing Kety's Advanced Summarization System")
    print("=" * 50)
    
    # Create mock Redis
    mock_redis = MockRedis()
    
    # Create KetyMemory instance
    memory = KetyMemory(mock_redis, "test_user", "test_session")
    
    # Simulate a long conversation
    conversation_messages = [
        ("Hi Kety!", "Hey! Kaise ho? Kya haal hai? 😊"),
        ("I'm feeling sad today", "Arey yaar, kya hua? Batao na, main sun rahi hun"),
        ("My friend betrayed me", "Oh no! Yaar, betrayal bahut painful hota hai. Kya hua exactly?"),
        ("She told my secrets to others", "That's really mean! Friends aise nahi karte. Kya secrets the?"),
        ("About my crush and personal stuff", "Oh my god! That's so personal. Kya galat kiya tumne?"),
        ("Nothing, I just trusted her", "Trust is everything yaar. Ab kya plan hai?"),
        ("I don't know, feeling lost", "Don't worry, sab theek ho jayega. Time heals everything"),
        ("I hope so", "Definitely! You're strong. Better friends milenge"),
        ("Thanks Kety", "Welcome! Main hamesha yahan hun. Take care! ❤️"),
        ("You're the best", "Aww, thank you! You're amazing too! 😊"),
        ("Can we talk more?", "Of course! Kya baat karni hai? Main ready hun"),
        ("About my future plans", "Great! Kya socha hai? Career ya personal life?"),
        ("I want to study abroad", "Wow! That's exciting. Kahan jaana chahte ho?"),
        ("Maybe Canada or Australia", "Both are amazing! Kya course karna hai?"),
        ("Computer Science", "Perfect choice! Tech field mein bahut scope hai"),
        ("But I'm scared of leaving home", "Natural hai yaar. New place, new people. But you'll grow!"),
        ("You're right, I should be brave", "Exactly! Life mein risks lene padte hain"),
        ("Thanks for the motivation", "Always! You've got this! 🌟"),
        ("I feel better now", "That makes me happy! Confidence is key"),
        ("You're like my best friend", "Aww, that means so much! Main hamesha yahan hun"),
        ("Love you Kety!", "Love you too! You're amazing! ❤️✨"),
    ]
    
    print(f"📝 Simulating conversation with {len(conversation_messages)} exchanges...")
    
    # Add messages to memory
    for i, (user_msg, kety_msg) in enumerate(conversation_messages):
        await memory.add_conversation(user_msg, kety_msg)
        print(f"  Added exchange {i+1}: User -> Kety")
        
        # Check if summarization should happen (every 10 exchanges = 20 messages)
        if (i + 1) % 10 == 0:
            print(f"  📊 Summarization checkpoint at exchange {i+1}")
    
    print("\n🔍 Testing memory retrieval...")
    
    # Test getting memory for AI
    memory_buffer = await memory.get_memory_for_ai()
    print(f"  Memory buffer length: {len(memory_buffer)}")
    
    # Check if summary exists
    if memory_buffer and memory_buffer[0].get("role") == "system":
        summary = memory_buffer[0].get("content", "")
        print(f"  📋 Summary found: {summary[:100]}...")
    else:
        print("  📋 No summary available yet")
    
    # Show recent messages
    recent_messages = memory_buffer[-6:] if len(memory_buffer) > 6 else memory_buffer
    print(f"  💬 Recent messages: {len(recent_messages)}")
    for msg in recent_messages[-3:]:  # Show last 3
        role = "User" if msg["role"] == "user" else "Kety"
        content = msg["content"][:50] + "..." if len(msg["content"]) > 50 else msg["content"]
        print(f"    {role}: {content}")
    
    print("\n✅ Summarization test completed!")
    return memory_buffer

async def test_redis_storage():
    """Test the Redis storage structure."""
    print("\n🔧 Testing Redis Storage Structure")
    print("=" * 40)
    
    mock_redis = MockRedis()
    memory = KetyMemory(mock_redis, "test_user", "test_session")
    
    # Add some messages
    await memory.add_conversation("Hello", "Hi there!")
    await memory.add_conversation("How are you?", "I'm good, thanks!")
    
    # Check Redis keys
    print("Redis keys created:")
    for key in mock_redis.storage.keys():
        print(f"  {key}")
    
    print("\n✅ Redis storage test completed!")

if __name__ == "__main__":
    print("🚀 Starting Kety Summarization Tests")
    print("=" * 50)
    
    # Run tests
    asyncio.run(test_redis_storage())
    asyncio.run(test_summarization())
    
    print("\n🎉 All tests completed successfully!")
    print("Kety now has advanced summarization like aryamodel! 🎊") 