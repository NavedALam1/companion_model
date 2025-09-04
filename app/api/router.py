from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional, Annotated
import logging

from app.api.schemas import (
    ChatRequest, ChatResponse, MoodTrackingRequest, MoodTrackingResponse,
     UserProfile
)
from app.characters.kety import KetyService
from app.characters.arya import AryaService
from app.characters.priya import PriyaService
from app.services.mood import MoodService
from app.common.utils import generate_session_id
from app.dependencies import token_dependency, redis_dependency, REDIS_TYPE

from app.tasks import update_health_status, get_health_status

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
kety_service = KetyService()
arya_service = AryaService()
priya_service = PriyaService()
mood_service = MoodService()



@router.post("/chat/kety", response_model=ChatResponse)
async def chat_with_kety(
    request: ChatRequest,
    authorized: Annotated[bool, Depends(token_dependency)],
    redis: Annotated[REDIS_TYPE, Depends(redis_dependency)],
):
    """
    Chat endpoint for Kety - Delhi-based girl who chats in Hinglish.
    """
    if authorized: 
        try:
            session_id = request.session_id or generate_session_id()
            # Use MoodService for mood detection instead of KetyService
            mood_detected = await mood_service.detect_mood(request.message)

            kety_response = await kety_service.generate_response(
                user_message=request.message,
                user_id=request.user_id,
                session_id=session_id,
                mood_level=mood_detected,
                context=request.context,
                redis=redis
            )
            
            return ChatResponse(
                message=kety_response,
                mood_detected=mood_detected,
                session_id=session_id
            )
            
        except Exception as e:
            logger.error(f"Error in Kety chat endpoint: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error processing chat request"
            )


@router.post("/chat/arya", response_model=ChatResponse)
async def chat_with_arya(
    request: ChatRequest,
    authorized: Annotated[bool, Depends(token_dependency)],
    redis: Annotated[REDIS_TYPE, Depends(redis_dependency)],
):
    """
    Chat endpoint for Arya - Mumbai-based boy who chats in Marathi.
    """
    if authorized: 
        try:
            session_id = request.session_id or generate_session_id()
            # Use MoodService for mood detection
            mood_detected = await mood_service.detect_mood(request.message)

            arya_response = await arya_service.generate_response(
                user_message=request.message,
                user_id=request.user_id,
                session_id=session_id,
                mood_level=mood_detected,
                context=request.context,
                redis=redis
            )
            
            return ChatResponse(
                message=arya_response,
                mood_detected=mood_detected,
                session_id=session_id
            )
            
        except Exception as e:
            logger.error(f"Error in Arya chat endpoint: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error processing chat request"
            )
        

@router.post("/chat/priya", response_model=ChatResponse)
async def chat_with_priya(
    request: ChatRequest,
    authorized: Annotated[bool, Depends(token_dependency)],
    redis: Annotated[REDIS_TYPE, Depends(redis_dependency)],
):
    """
    Chat endpoint for Priya - Hyderabad-based girl who chats in Telugu.
    """
    if authorized: 
        try:
            session_id = request.session_id or generate_session_id()
            # Use MoodService for mood detection
            mood_detected = await mood_service.detect_mood(request.message)

            priya_response = await priya_service.generate_response(
                user_message=request.message,
                user_id=request.user_id,
                session_id=session_id,
                mood_level=mood_detected,
                context=request.context,
                redis=redis
            )
            
            return ChatResponse(
                message=priya_response,
                mood_detected=mood_detected,
                session_id=session_id
            )
            
        except Exception as e:
            logger.error(f"Error in Priya chat endpoint: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error processing chat request"
            )


@router.post("/mood/track", response_model=MoodTrackingResponse)
async def track_mood(
    request: MoodTrackingRequest,
    authorized: Annotated[bool, Depends(token_dependency)]
):
    """
    Track user's mood and get insights.
    """
    if authorized:  
        try:
            await mood_service.store_mood(
                user_id=request.user_id,
                mood_level=request.mood_level,
                notes=request.notes,
                activities=request.activities
            )
            
            insights = await mood_service.generate_insights(request.user_id)
            
            return MoodTrackingResponse(
                user_id=request.user_id,
                mood_level=request.mood_level,
                insights=insights
            )
            
        except Exception as e:
            logger.error(f"Error in mood tracking: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error tracking mood"
            )



@router.get("/user/{user_id}/profile", response_model=UserProfile)
async def get_user_profile(
    user_id: str,
    authorized: Annotated[bool, Depends(token_dependency)]
):
    """
    Get user profile information.
    """
    if authorized:
        try:
            # This would typically fetch from database
            # For now, return a basic profile
            return UserProfile(
                user_id=user_id,
                name=None,
                preferences={}
            )
            
        except Exception as e:
            logger.error(f"Error getting user profile: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error retrieving user profile"
            )


@router.get("/user/{user_id}/mood/history")
async def get_mood_history(
    user_id: str,
    authorized: Annotated[bool, Depends(token_dependency)],
    limit: int = 30
):
    """
    Get user's mood history.
    """
    if authorized: 
        try:
            mood_history = await mood_service.get_mood_history(user_id, limit)
            return {"user_id": user_id, "mood_history": mood_history}
            
        except Exception as e:
            logger.error(f"Error getting mood history: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error retrieving mood history"
            )



@router.get("/health/status")
async def get_health_status(
    authorized: Annotated[bool, Depends(token_dependency)]
):
    """
    Get the current health status of Azure OpenAI deployments.
    """
    if authorized:
        try:
            health_status = get_health_status()
            return {
                "status": "success",
                "health_status": health_status,
                "message": "Health status retrieved successfully"
            }
        except Exception as e:
            logger.error(f"Error getting health status: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error retrieving health status"
            )


@router.post("/health/update")
async def update_health_status_endpoint(
    authorized: Annotated[bool, Depends(token_dependency)]
):
    """
    Manually trigger health status update for Azure OpenAI deployments.
    """
    if authorized:
        try:
            updated_status = update_health_status()
            return {
                "status": "success",
                "health_status": updated_status,
                "message": "Health status updated successfully"
            }
        except Exception as e:
            logger.error(f"Error updating health status: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error updating health status"
            ) 