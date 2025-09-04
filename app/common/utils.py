import uuid
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def generate_session_id() -> str:
    """
    Generate a unique session ID.
    """
    return str(uuid.uuid4())

def format_timestamp(timestamp: datetime) -> str:
    """
    Format timestamp for API responses.
    """
    return timestamp.isoformat()

def sanitize_message(message: str) -> str:
    """
    Sanitize user message for safe processing.
    """
    if not message:
        return ""
    
    # Remove potentially harmful characters
    sanitized = message.strip()
    return sanitized

def validate_user_id(user_id: str) -> bool:
    """
    Validate user ID format.
    """
    if not user_id or not user_id.strip():
        return False
    
    # Basic validation - can be enhanced based on your requirements
    if len(user_id) < 3 or len(user_id) > 50:
        return False
    
    return True

def log_api_call(endpoint: str, user_id: str, status_code: int, duration_ms: float):
    """
    Log API call for monitoring.
    """
    logger.info(
        f"API Call - Endpoint: {endpoint}, User: {user_id}, "
        f"Status: {status_code}, Duration: {duration_ms:.2f}ms"
    ) 