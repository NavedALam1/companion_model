#!/usr/bin/env python3
"""
Generic Memory System for AI Characters
This provides a reusable memory system that any character can use.
Based on the existing KetyMemory system.
"""

import logging
import json
import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional, Union
from enum import Enum

from app.tasks import get_healthy_deployment_config
import openai

logger = logging.getLogger(__name__)

class MemoryType(Enum):
    """Types of memory storage."""
    CONVERSATION = "conversation"
    MOOD = "mood"
    CRISIS = "crisis"
    PERSONALITY = "personality"
    CONTEXT = "context"

class RedisCache:
    """Advanced cache that uses Redis as a backend with summarization support."""

    def __init__(self, redis_, key: str, timeout: int = 900, max_messages: int = 500):
        """Initialize RedisCache instance.

        Args:
            redis_: Redis instance.
            key: A string representing the cache key.
            timeout: An integer representing the expiration time for cache entries in seconds.
            max_messages: Maximum number of messages to keep in cache.
        """
        self.redis = redis_
        self.key = key
        self.timeout = timeout
        self.max_messages = max_messages

    def _key(self, idx) -> str:
        """Compute the key with the given index."""
        return str(self.key) + "_" + str(idx)

    async def lookup(self, decoded=True) -> Optional[List[Dict[str, str]]]:
        """Look up and retrieve cached data based on the key."""
        idx = 0
        generations = []

        # Loop until no more cached values are found
        while await self.redis.get(self._key(idx)):
            result = await self.redis.get(self._key(idx))

            if not result:
                break
            elif isinstance(result, bytes):
                result = result.decode()

            # Decode the cached value if required
            if decoded:
                result = json.loads(result)
                generations.append(result)
            else:
                generations.append(result)

            idx += 1
        return generations

    async def update(self, messages: List[Dict[str, str]]) -> None:
        """Update the cache with the provided messages."""
        # Retrieve existing cache entries
        generations = await self.lookup(decoded=False)

        # Convert and add new messages to the generations list
        for i, obj in enumerate(messages):
            generations.append(json.dumps(obj))

        # Keep only the last max_messages
        if len(generations) > self.max_messages:
            generations = generations[-self.max_messages:]
            logger.info(f"Truncated conversation to last {self.max_messages} messages")

        # Clear old keys first
        await self._clear_old_keys(len(generations))

        # Store the updated generations in Redis cache
        for i, generation in enumerate(generations):
            await self.redis.set(self._key(idx=i), generation)

    async def _clear_old_keys(self, current_count: int):
        """Clear old Redis keys beyond the current count."""
        try:
            # Delete keys beyond the current count
            idx = current_count
            while True:
                key = self._key(idx)
                exists = await self.redis.exists(key)
                if not exists:
                    break
                await self.redis.delete(key)
                idx += 1
            logger.info(f"Cleared old Redis keys beyond index {current_count}")
        except Exception as e:
            logger.error(f"Error clearing old keys: {str(e)}")



class CharacterMemory:
    """
    Generic memory system for AI characters.
    Based on the original KetyMemory but made generic for any character.
    """
    
    def __init__(
        self, 
        redis_instance, 
        character_name: str,
        user_id: str, 
        session_id: str,
        timeout: int = 900
    ):
        """
        Initialize character memory system.
        
        Args:
            redis_instance: Redis connection
            character_name: Name of the character (e.g., "kety", "arya")
            user_id: User identifier
            session_id: Session identifier
            timeout: Redis timeout in seconds
        """
        self.redis = redis_instance
        self.character_name = character_name.lower()
        self.user_id = user_id
        self.session_id = session_id

        
        # Cache key for this character/user/session
        self.cache_key = f"{self.character_name}_chat_{user_id}_{session_id}"
        self.timeout = timeout
        
        # Initialize cache with message limit
        self.cache = RedisCache(redis_instance, self.cache_key, self.timeout, max_messages=500)
        
        # Memory settings
        self.last_processed_index = 0
        
        # In-memory fallback when Redis is not available
        self.memory_fallback = {}
        
        # Auto-configure Azure OpenAI if available
        try:
            deployment_config = get_healthy_deployment_config()
            if deployment_config and deployment_config.get("api_key"):
                self.use_azure = True
                self.deployment_name = deployment_config["deployment_name"]
                logger.info(f"Auto-configured Azure OpenAI for {self.character_name} memory")
            else:
                self.use_azure = False
                self.deployment_name = None
                logger.info(f"Azure OpenAI not available, using fallback for {self.character_name} memory")
        except Exception as e:
            self.use_azure = False
            self.deployment_name = None
            logger.warning(f"Could not configure Azure OpenAI for {self.character_name} memory: {e}")
        
        logger.info(f"Initialized {self.character_name} memory for user {user_id}")

    async def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history from Redis or memory fallback."""
        try:
            # Try Redis first
            if self.redis:
                history = await self.cache.lookup()
                if history:
                    return history
            
            # Fallback to in-memory storage
            return self.memory_fallback.get(self.cache_key, [])
            
        except Exception as e:
            logger.error(f"Error getting conversation history: {str(e)}")
            # Return in-memory fallback
            return self.memory_fallback.get(self.cache_key, [])



    async def add_conversation(self, user_message: str, character_response: str):
        """Add new conversation to memory."""
        try:
            history = await self.get_conversation_history()
            
            # Add new messages
            new_messages = [
                {
                    "role": "user",
                    "content": user_message,
                    "timestamp": datetime.now().isoformat()
                },
                {
                    "role": "assistant", 
                    "content": character_response,
                    "timestamp": datetime.now().isoformat()
                }
            ]
            
            # Add to history
            history.extend(new_messages)
            
            # Keep only last 500 messages (as per Redis limit)
            if len(history) > 500:
                history = history[-500:]
            
            # Try to store in Redis
            if self.redis:
                try:
                    await self.cache.update(history)
                except Exception as e:
                    logger.error(f"Redis storage failed, using memory fallback: {str(e)}")
                    self.memory_fallback[self.cache_key] = history
            else:
                # Use in-memory fallback
                self.memory_fallback[self.cache_key] = history
            
            logger.info(f"Added conversation to {self.character_name} memory")
            
        except Exception as e:
            logger.error(f"Error adding conversation to memory: {str(e)}")
            # Ensure we still store in memory fallback
            history = self.memory_fallback.get(self.cache_key, [])
            history.append({
                "role": "user",
                "content": user_message,
                "timestamp": datetime.now().isoformat()
            })
            history.append({
                "role": "assistant", 
                "content": character_response,
                "timestamp": datetime.now().isoformat()
            })
            if len(history) > 500:
                history = history[-500:]
            self.memory_fallback[self.cache_key] = history

    async def get_memory_for_ai(self) -> List[Dict[str, str]]:
        """Get memory optimized for AI context (recent messages only)."""
        try:
            # Get recent messages
            history = await self.get_conversation_history()
            recent_messages = history[-30:]  # Last 30 messages
            
            return recent_messages
            
        except Exception as e:
            logger.error(f"Error getting memory for AI: {str(e)}")
            # Fallback to simple history
            return await self.get_conversation_history()

    async def get_full_memory_for_ai(self) -> List[Dict[str, str]]:
        """Get ALL conversation history for deep memory search."""
        try:
            # Get all conversation history
            history = await self.get_conversation_history()
            
            return history
            
        except Exception as e:
            logger.error(f"Error getting full memory for AI: {str(e)}")
            return await self.get_conversation_history()

    async def store_mood(self, mood_level: str, timestamp: Optional[datetime] = None):
        """Store mood data for the user."""
        try:
            if timestamp is None:
                timestamp = datetime.now()
            
            mood_data = {
                "mood": mood_level,
                "timestamp": timestamp.isoformat(),
                "character": self.character_name
            }
            
            # Store in Redis with character-specific key
            mood_key = f"{self.character_name}:{self.user_id}:{self.session_id}:mood"
            await self.redis.set(mood_key, json.dumps(mood_data))
            logger.info(f"Stored mood {mood_level} for {self.character_name}")
            
        except Exception as e:
            logger.error(f"Error storing mood: {e}")

    async def get_mood_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get mood history for the user."""
        try:
            # This could be expanded to store multiple mood entries
            mood_key = f"{self.character_name}:{self.user_id}:{self.session_id}:mood"
            data = await self.redis.get(mood_key)
            if data:
                return [json.loads(data)]
            return []
        except Exception as e:
            logger.error(f"Error getting mood history: {e}")
            return []

    async def clear_memory(self):
        """Clear all memory for this user/character."""
        try:
            # Clear conversation history
            await self.cache.update([])
            
            # Clear mood data
            mood_key = f"{self.character_name}:{self.user_id}:{self.session_id}:mood"
            await self.redis.delete(mood_key)
            
            # Reset in-memory variables
            self.last_processed_index = 0
            
            # Clear memory fallback
            if self.cache_key in self.memory_fallback:
                del self.memory_fallback[self.cache_key]
            
            logger.info(f"Cleared memory for {self.character_name}")
            
        except Exception as e:
            logger.error(f"Error clearing memory: {e}")

# Character-specific memory classes
# All characters now use the same generic memory system

# Factory function for creating character memory
def create_character_memory(
    redis_instance, 
    character_name: str,
    user_id: str, 
    session_id: str,
    **kwargs
) -> CharacterMemory:
    """
    Factory function to create character memory.
    All characters use the same generic memory system.
    
    Args:
        redis_instance: Redis connection
        character_name: Name of the character
        user_id: User identifier
        session_id: Session identifier
        **kwargs: Additional arguments for memory configuration
        
    Returns:
        Generic CharacterMemory instance for all characters
    """
    # All characters use the same generic memory system
    return CharacterMemory(redis_instance, character_name, user_id, session_id, **kwargs)
