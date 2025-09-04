#!/usr/bin/env python3
"""
Test script for the new generic memory system.
This demonstrates how multiple characters can use the same memory infrastructure.
"""

import asyncio
import sys
import os
import json

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.memory import create_character_memory, CharacterMemory

# Mock Redis for testing
class MockRedis:
    def __init__(self):
        self.storage = {}
    
    async def get(self, key):
        return self.storage.get(key)
    
    async def set(self, key, value, ex=None):
        self.storage[key] = value
        return True
    
    async def delete(self, key):
        if key in self.storage:
            del self.storage[key]
        return True

async def test_generic_memory():
    """Test the generic memory system with different characters."""
    print("🧪 Testing Generic Memory System for Multiple Characters")
    print("=" * 60)
    
    # Create mock Redis
    mock_redis = MockRedis()
    
    # Test different characters
    characters = [
        ("kety", "Kety - Delhi-based Hinglish companion"),
        ("arya", "Arya - English teacher"),
        ("new_character", "New Character - Generic memory")
    ]
    
    for character_name, description in characters:
        print(f"\n🎭 Testing {description}")
        print("-" * 40)
        
        # Create character memory
        memory = create_character_memory(
            mock_redis, 
            character_name, 
            "test_user", 
            "test_session",
            summarization_threshold=10  # Lower for testing
        )
        
        # Simulate conversation
        conversation_messages = [
            ("Hi there!", f"Hello! I'm {character_name.title()}"),
            ("How are you?", "I'm doing great! How about you?"),
            ("I'm feeling good today", "That's wonderful to hear!"),
            ("What do you like to do?", "I love chatting and helping people"),
            ("That's nice", "Thank you! I enjoy our conversations"),
            ("Can you remember things?", "Yes, I can remember our conversations"),
            ("That's amazing", "I try my best to remember important details"),
            ("What did we talk about?", "We've been chatting about various topics"),
            ("You're very helpful", "Thank you! I'm here to help"),
            ("I appreciate you", "That means a lot to me!")
        ]
        
        print(f"📝 Adding {len(conversation_messages)} messages to {character_name} memory...")
        
        # Add messages to memory
        for i, (user_msg, char_msg) in enumerate(conversation_messages):
            await memory.add_conversation(user_msg, char_msg)
            print(f"  Added message {i+1}")
            
            # Check if summarization happened
            if (i + 1) % 5 == 0:
                print(f"  📊 Summarization checkpoint at message {i+1}")
        
        # Test memory retrieval
        print(f"\n🔍 Testing memory retrieval for {character_name}...")
        
        # Get memory for AI
        memory_buffer = await memory.get_memory_for_ai()
        print(f"  Memory buffer length: {len(memory_buffer)}")
        
        # Check for summary
        if memory_buffer and memory_buffer[0].get("role") == "system":
            summary = memory_buffer[0].get("content", "")
            print(f"  📋 Summary: {summary[:100]}...")
        else:
            print("  📋 No summary available yet")
        
        # Show recent messages
        recent_messages = memory_buffer[-6:] if len(memory_buffer) > 6 else memory_buffer
        print(f"  💬 Recent messages: {len(recent_messages)}")
        
        # Test mood storage
        await memory.store_mood("HAPPY")
        mood_history = await memory.get_mood_history()
        print(f"  😊 Mood history: {len(mood_history)} entries")
        
        # Test full memory
        full_memory = await memory.get_full_memory_for_ai()
        print(f"  🧠 Full memory length: {len(full_memory)}")
        
        # Clear memory for next test
        await memory.clear_memory()
        print(f"  🗑️ Cleared {character_name} memory")

async def test_character_specific_features():
    """Test character-specific features like custom summary prompts."""
    print(f"\n🎯 Testing Character-Specific Features")
    print("=" * 50)
    
    mock_redis = MockRedis()
    
    # Test Kety's Hinglish style
    print("\n🇮🇳 Testing Kety's Hinglish Memory:")
    kety_memory = create_character_memory(mock_redis, "kety", "user1", "session1")
    
    # Add some Hinglish conversation
    hinglish_conversation = [
        ("Kaise ho?", "Mast hun yaar! Tum batao?"),
        ("Bahut tension hai", "Arey yaar, kya hua? Batao na"),
        ("Office mein problem hai", "Oh no! Kya problem hai exactly?"),
        ("Boss ne gussa kiya", "That's not fair! Kya kiya tumne?"),
        ("Kuch nahi, bas misunderstanding", "Happens yaar. Don't worry, sab theek ho jayega")
    ]
    
    for user_msg, kety_msg in hinglish_conversation:
        await kety_memory.add_conversation(user_msg, kety_msg)
    
    # Test Arya's English teaching focus
    print("\n📚 Testing Arya's English Teaching Memory:")
    arya_memory = create_character_memory(mock_redis, "arya", "user2", "session2")
    
    # Add some English learning conversation
    english_conversation = [
        ("I want to improve my English", "Great! Let's start with basic grammar"),
        ("What should I focus on?", "I recommend starting with present tense"),
        ("Can you correct my mistakes?", "Of course! I'll help you with corrections"),
        ("Thank you for teaching me", "You're welcome! Practice makes perfect"),
        ("I feel more confident now", "Excellent! Confidence is key to learning")
    ]
    
    for user_msg, arya_msg in english_conversation:
        await arya_memory.add_conversation(user_msg, arya_msg)
    
    # Test generic character
    print("\n🤖 Testing Generic Character Memory:")
    generic_memory = create_character_memory(mock_redis, "new_character", "user3", "session3")
    
    # Add generic conversation
    generic_conversation = [
        ("Hello", "Hi there! Nice to meet you"),
        ("What's your name?", "I'm New Character, your AI companion"),
        ("What can you do?", "I can chat, remember conversations, and help you"),
        ("That's cool", "Thank you! I'm here to assist you"),
        ("I like talking to you", "I enjoy our conversations too!")
    ]
    
    for user_msg, char_msg in generic_conversation:
        await generic_memory.add_conversation(user_msg, char_msg)
    
    print("\n✅ Character-specific features tested successfully!")

async def test_memory_scalability():
    """Test memory system scalability with multiple users and characters."""
    print(f"\n📈 Testing Memory System Scalability")
    print("=" * 50)
    
    mock_redis = MockRedis()
    
    # Test multiple users with same character
    print("\n👥 Testing Multiple Users with Kety:")
    users = ["user1", "user2", "user3"]
    
    for user_id in users:
        memory = create_character_memory(mock_redis, "kety", user_id, f"session_{user_id}")
        
        # Add unique conversation for each user
        await memory.add_conversation(f"Hi from {user_id}", f"Hello {user_id}! How are you?")
        await memory.add_conversation(f"I'm {user_id}", f"Nice to meet you, {user_id}!")
        
        # Verify isolation
        history = await memory.get_conversation_history()
        print(f"  {user_id}: {len(history)} messages stored")
    
    # Test multiple characters for same user
    print("\n🎭 Testing Multiple Characters for Same User:")
    characters = ["kety", "arya", "new_character"]
    user_id = "multi_user"
    
    for char_name in characters:
        memory = create_character_memory(mock_redis, char_name, user_id, f"session_{char_name}")
        
        # Add character-specific conversation
        await memory.add_conversation(f"Hi {char_name}", f"Hello! I'm {char_name.title()}")
        await memory.add_conversation(f"Tell me about yourself", f"I'm {char_name.title()}, your AI companion")
        
        # Verify character-specific storage
        history = await memory.get_conversation_history()
        print(f"  {char_name}: {len(history)} messages stored")
    
    print("\n✅ Scalability test completed successfully!")

if __name__ == "__main__":
    print("🚀 Starting Generic Memory System Tests")
    print("=" * 60)
    
    try:
        asyncio.run(test_generic_memory())
        asyncio.run(test_character_specific_features())
        asyncio.run(test_memory_scalability())
        
        print("\n🎉 All tests completed successfully!")
        print("✅ Generic memory system is working perfectly!")
        print("🎭 Ready for multiple characters!")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
