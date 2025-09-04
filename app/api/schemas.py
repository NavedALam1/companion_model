from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class MoodLevel(str, Enum):
    VERY_HAPPY = "very_happy"
    HAPPY = "happy"
    NEUTRAL = "neutral"
    SAD = "sad"
    VERY_SAD = "very_sad"
    ANXIOUS = "anxious"
    STRESSED = "stressed"
    ANGRY = "angry"



class ChatRequest(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    message: str = Field(..., description="User's message")
    session_id: Optional[str] = Field(None, description="Session identifier")
    mood_level: Optional[MoodLevel] = Field(None, description="User's current mood")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class ChatResponse(BaseModel):
    message: str = Field(..., description="Companion's response")
    mood_detected: Optional[MoodLevel] = Field(None, description="Detected mood from user's message")
    session_id: str = Field(..., description="Session identifier")
    timestamp: datetime = Field(default_factory=datetime.now)


class MoodTrackingRequest(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    mood_level: MoodLevel = Field(..., description="User's mood level")
    notes: Optional[str] = Field(None, description="Additional notes about mood")
    activities: Optional[List[str]] = Field(None, description="Activities that might affect mood")


class MoodTrackingResponse(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    mood_level: MoodLevel = Field(..., description="Recorded mood level")
    timestamp: datetime = Field(default_factory=datetime.now)
    insights: Optional[str] = Field(None, description="AI-generated insights about mood patterns")


class UserProfile(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    name: Optional[str] = Field(None, description="User's preferred name")
    preferences: Dict[str, Any] = Field(default_factory=dict, description="User preferences")
    created_at: datetime = Field(default_factory=datetime.now)
    last_active: datetime = Field(default_factory=datetime.now)


class SessionInfo(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    user_id: str = Field(..., description="User identifier")
    start_time: datetime = Field(default_factory=datetime.now)
    message_count: int = Field(0, description="Number of messages in session")
    current_mood: Optional[MoodLevel] = Field(None, description="Current mood in session") 