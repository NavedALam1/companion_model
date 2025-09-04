#!/usr/bin/env python3
"""
Debug script to test Kety's memory system.
"""

import asyncio
import logging
from app.characters.kety import KetyService, KetyMemory
from app.dependencies import redis_dependency

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_memory():
    """Test Kety's memory system."""
    logger.info("🧪 Testing Kety's Memory System")
    logger.info("=" * 50)
    
    # Initialize service
    kety_service = KetyService()
    
    # Test user and session
    user_id = "test_user_123"
    session_id = "debug_session_123"
    
    # Test messages
    test_messages = [
        "Hello Kety!",
        "My name is Rahul",
        "What's my name?",
        "How are you doing?",
        "Do you remember my name?"
    ]
    
    logger.info(f"👤 User ID: {user_id}")
    logger.info(f"🆔 Session ID: {session_id}")
    logger.info(f"📝 Testing {len(test_messages)} messages")
    
    # Test each message
    for i, message in enumerate(test_messages, 1):
        logger.info(f"\n--- Message {i}: '{message}' ---")
        
        try:
            # Generate response
            response = await kety_service.generate_response(
                user_message=message,
                user_id=user_id,
                session_id=session_id
            )
            
            logger.info(f"🤖 Kety: {response}")
            
            # Test memory retrieval
            memory = KetyMemory(None, user_id, session_id)  # Use in-memory fallback
            history = await memory.get_conversation_history()
            logger.info(f"📚 Memory has {len(history)} messages stored")
            
            # Show recent messages
            if history:
                recent = history[-4:]  # Last 2 exchanges
                logger.info("📖 Recent conversation:")
                for msg in recent:
                    role = "👤 User" if msg['role'] == 'user' else "🤖 Kety"
                    logger.info(f"  {role}: {msg['content']}")
            
        except Exception as e:
            logger.error(f"❌ Error: {str(e)}")
    
    logger.info("\n✅ Memory test completed!")

if __name__ == "__main__":
    asyncio.run(test_memory()) 