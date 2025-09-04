#!/usr/bin/env python3
"""
Base Character Service
Generic service that all AI characters can inherit from.
Contains common logic for memory, AI generation, and response handling.
"""

import openai
import logging
from typing import Optional, Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential
from datetime import datetime

from app.config import settings
from app.api.schemas import MoodLevel
from app.dependencies import redis_dependency, REDIS_TYPE
from app.tasks import get_healthy_deployment_config
from app.services.memory import create_character_memory

logger = logging.getLogger(__name__)

class BaseCharacterService:
    """
    Base class for all AI character services.
    Provides common functionality for memory, AI generation, and response handling.
    """
    
    def __init__(self, character_name: str):
        """
        Initialize base character service.
        
        Args:
            character_name: Name of the character (e.g., "kety", "arya", "ravi")
        """
        self.character_name = character_name.lower()
        
        # Get healthy deployment configuration (Primary or Secondary Azure)
        deployment_config = get_healthy_deployment_config()
        
        # Always use Azure OpenAI (Primary or Secondary region)
        if deployment_config and deployment_config.get("api_key"):
            # Configure Azure OpenAI
            openai.api_type = "azure"
            openai.api_key = deployment_config["api_key"]
            openai.api_base = deployment_config["api_base"]
            openai.api_version = "2023-05-15"
            self.deployment_name = deployment_config["deployment_name"]
            self.use_azure = True
            logger.info(f"Using Azure OpenAI deployment: {self.deployment_name}")
        else:
            # Fallback to regular OpenAI only if both Azure regions fail
            openai.api_key = settings.OPENAI_API_KEY
            self.use_azure = False
            logger.warning("Both Azure regions unhealthy, falling back to regular OpenAI")
            logger.info("Using regular OpenAI")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_response(
        self,
        user_message: str,
        user_id: str,
        session_id: str,
        mood_level: Optional[MoodLevel] = None,
        context: Optional[Dict[str, Any]] = None,
        redis: Optional[REDIS_TYPE] = None
    ) -> str:
        """
        Generate character response with memory - generic implementation.
        """
        try:
            # Use passed Redis instance or fallback to dependency
            redis_instance = redis
            if redis_instance is None:
                try:
                    redis_instance = await redis_dependency()
                except Exception as e:
                    logger.warning(f"Redis connection failed, using in-memory fallback: {str(e)}")
                    redis_instance = None
                
            # Use the generic memory system
            memory = create_character_memory(redis_instance, self.character_name, user_id, session_id)
            
            # Pass Azure config to memory
            memory.use_azure = self.use_azure
            memory.deployment_name = self.deployment_name
            
            # Get all conversation history (whole session)
            memory_buffer = await memory.get_full_memory_for_ai()
            
            # Build character-specific personality prompt
            prompt = self._build_character_prompt(
                user_message=user_message,
                mood_level=mood_level,
                context=context,
                history=memory_buffer
            )

            # Prepare messages for OpenAI API
            messages = []
            
            # Add system prompt first
            messages.append({"role": "system", "content": prompt})
            
            # Add memory buffer (all previous messages)
            for msg in memory_buffer:
                messages.append({"role": msg["role"], "content": msg["content"]})
            
            # Add current user message
            messages.append({"role": "user", "content": user_message})

            logger.info(f"{self.character_name.title()} prompt: {prompt}")
            logger.info(f"User message: {user_message}")
            logger.info(f"Memory buffer length: {len(memory_buffer)}")
            logger.info(f"Total messages to AI: {len(messages)}")
            logger.info(f"Using Azure: {self.use_azure}")
            logger.info(f"Model: {self.deployment_name if self.use_azure else 'gpt-3.5-turbo'}")

            # Generate response using AI
            response = openai.ChatCompletion.create(
                engine=self.deployment_name if self.use_azure else "gpt-3.5-turbo",
                messages=messages,
                max_tokens=200,
                temperature=0.8,
                presence_penalty=0.1,
                frequency_penalty=0.1
            )

            character_response = response.choices[0].message.content.strip()
            logger.info(f"{self.character_name.title()} Response: {character_response}")
            
            # Store conversation in memory
            await memory.add_conversation(user_message, character_response)
            
            return character_response

        except Exception as e:
            logger.error(f"Error generating {self.character_name} response: {str(e)}")
            logger.error(f"Error type: {type(e)}")
            return self._get_fallback_response()

    def _build_character_prompt(
        self,
        user_message: str,
        mood_level: Optional[MoodLevel] = None,
        context: Optional[Dict[str, Any]] = None,
        history: List[Dict[str, str]] = None
    ) -> str:
        """
        Build character-specific personality prompt.
        This method should be overridden by each character.
        
        Args:
            user_message: Current user message
            mood_level: User's current mood
            context: Additional context
            history: Conversation history
            
        Returns:
            Character-specific prompt string
        """
        raise NotImplementedError(f"Character {self.character_name} must implement _build_character_prompt")

    def _get_fallback_response(self) -> str:
        """
        Provide a fallback response in character's style.
        This method should be overridden by each character.
        """
        raise NotImplementedError(f"Character {self.character_name} must implement _get_fallback_response")
